"""Engine step (tools/auto_intake/engine_step.sh), run against a fake gh and local git remotes.

Invariants checked:
  R1 a canon release is published only when canon main's live-kernel files differ from the
     newest canon-v release (auto-intake merge, rollback or revert alike)
  R2 at most one release per day; an existing tag is never overwritten
  S1 the site moves only to a released bundle that already carries its DIGEST, read offline from
     what the fetch phase downloaded
  S2 the site moves only through the app's own scripts/sync-canon-bundle.sh, on a branch with a PR,
     never on main
  S3 an up-to-date site, or one without a sync script that reads CANON_ASSETS_DIR, is left alone
  S4 when the newest release has no DIGEST yet, fetch waits up to DIGEST_WAIT seconds of wall-clock
     time for it, then falls back to the newest release that has one, with an ALERT naming both; a
     release without a DIGEST is never taken. The default wait covers the slowest release on record
     and leaves the rest of the engine's 15-minute fetch step room to finish
  AI-9 the build phase refuses to run with any credential in reach; the publish phase opens a PR
     only for a patch inside that change's allowed paths, and without PHASE nothing drafts
  AI-10 red, missing or stalled checks, and every refusal, are ALERT lines and lines in $AI_ALERTS
  AI-11 ViridisOS and the site are judged on origin/main as fetch left it, so a refresh the sweep
     merged after the engine checked out is not redone or reported as a failure; a failing test
     run names its failing suites in the alert and shows their output in the step log
  AI-14 a night on which the drafter is given a candidate and leaves nothing (no package and no
     decline) is an ALERT naming the statement; a failed draft is reported once, not twice
  N2 os/evidence.json follows the certified index through its own one-file PR; a change with any
     other path is refused
"""
import datetime
import os
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEP = ROOT / "tools" / "auto_intake" / "engine_step.sh"
CRED = re.compile(r"TOKEN|SECRET|PASSWORD|API_KEY|PRIVATE_KEY|CREDENTIAL")
# Every input the step reads from its environment. Base.setUp drops all of them from the copied
# environment, so a test sees only what it sets itself: the nightly that runs these tests sets
# AI_DECISIONS, and the copy once sent the I3 hold line to the engine's decision log instead of
# the test's alert file (canon intake blocked 2026-12-14..15). EnvIsolation keeps this list
# complete against the script.
ENGINE_INPUTS = ("PHASE", "STEPS", "CANON", "CANON_REPO", "OS_REPO", "SITE_REPO", "SITE", "VIRIDISOS",
                 "RESEARCH", "AI_IN", "AI_OUT", "AI_ALERTS", "AI_DECISIONS", "DRAFT", "SINCE",
                 "STALL_HOURS", "NOW_EPOCH", "GIT_REMOTE_BASE", "DIGEST_WAIT", "DIGEST_POLL")

FAKE_GH = r"""#!/usr/bin/env bash
# Minimal gh stand-in: answers only what engine_step.sh asks.
echo "gh $*" >> "$FAKE_LOG"
args=" $* "
case "$1 $2" in
  "release list")
    if [[ "$args" == *"reverse"* ]]; then for t in ${FAKE_RELEASES:-${FAKE_LATEST:-}}; do echo "$t"; done
    else [ -n "${FAKE_LATEST:-}" ] && echo "$FAKE_LATEST ${FAKE_LATEST_AT:-2026-11-14T00:00:00Z}"; fi;;
  "release view")
    tag="$3"
    if [[ "$args" == *" --json assets "* ]]; then
      [ -z "${FAKE_VIEW_SLEEP:-}" ] || sleep "$FAKE_VIEW_SLEEP"   # a slow GitHub
      if [ -n "${FAKE_DIGEST_AFTER:-}" ]; then   # the DIGEST lands after N asset views (os-bundle timing)
        n=$(( $(cat "$FAKE_LOG.views" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$FAKE_LOG.views"
        [ "$n" -ge "$FAKE_DIGEST_AFTER" ] && echo "os-bundle-$tag.DIGEST"
      elif [ -n "${FAKE_DIGESTED+set}" ]; then   # only these tags carry a DIGEST
        [[ " $FAKE_DIGESTED " == *" $tag "* ]] && echo "os-bundle-$tag.DIGEST"
      else
        for a in ${FAKE_ASSETS:-}; do echo "$a"; done
      fi
    else
      [[ " ${FAKE_EXISTING:-} ${FAKE_LATEST:-} " == *" $tag "* ]] || exit 1
    fi;;
  "release create") echo "created $3" >> "$FAKE_LOG";;
  "release download")
    dir=""; prev=""
    for a in "$@"; do [ "$prev" = "-D" ] && dir="$a"; prev="$a"; done
    mkdir -p "$dir"
    if [ -n "${FAKE_DIGESTED+set}${FAKE_DIGEST_AFTER:-}" ]; then
      for a in "os-bundle-$3.tar.gz" "os-bundle-$3.DIGEST"; do echo "asset $a" > "$dir/$a"; done
    else for a in ${FAKE_ASSETS:-}; do echo "asset $a" > "$dir/$a"; done; fi;;
  "pr list")
    if [[ "$args" == *"number,createdAt"* ]]; then printf '%s\n' "${FAKE_PRS:-}" | sed '/^$/d'; fi;;
  "pr checks")
    if [[ "$args" == *"state,link"* ]]; then printf '%s\n' "${FAKE_CHECK_LINKS:-}" | sed '/^$/d'; else printf '%s' "${FAKE_CHECKS:-}"; fi;;
  "run rerun") echo "rerun $3" >> "$FAKE_LOG";;
  "pr merge") echo "merged $3" >> "$FAKE_LOG";;
  "pr view") echo "${FAKE_HEAD:-abc123}";;
  "api "*)
    if [[ "$2" == *"/check-runs"* && -n "${FAKE_CHECKRUNS_DENIED:-}${FAKE_API_DENIED:-}" ]]; then
      echo "gh: Resource not accessible by personal access token (HTTP 403)" >&2; exit 1; fi
    if [[ "$2" =~ /actions/runs/[0-9]+$ ]]; then printf '%s' "${FAKE_RUN_ATTEMPT:-1}"; exit 0; fi
    if [[ "$2" == *"/actions/runs"* ]]; then
      if [ -n "${FAKE_API_DENIED:-}" ]; then echo "gh: Resource not accessible by personal access token (HTTP 403)" >&2; exit 1; fi
      printf '%s' "${FAKE_RUN_STATES:-}"; exit 0; fi
    printf '%s' "${FAKE_API_STATES:-}";;
  "pr create")
    prev=""; for a in "$@"; do
      [ "$prev" = "--title" ] && echo "title: $a" >> "$FAKE_LOG"
      [ "$prev" = "--body-file" ] && { echo "body:" >> "$FAKE_LOG"; cat "$a" >> "$FAKE_LOG"; }
      prev="$a"; done
    echo "pr-created" >> "$FAKE_LOG";;
  *) echo "unexpected gh call: $*" >&2; exit 2;;
esac
"""

SYNC = """#!/usr/bin/env bash
# fake site sync script: pins the canon release tag in os-bundle/pin, from $CANON_ASSETS_DIR
set -e
if [ "$1" = "--check" ]; then [ "$(cat os-bundle/pin 2>/dev/null)" = "$2" ]; exit $?; fi
[ -f "$CANON_ASSETS_DIR/os-bundle-$1.DIGEST" ]
mkdir -p os-bundle && echo "$1" > os-bundle/pin
"""

REFRESH = """import pathlib, sys
args = sys.argv
want = (pathlib.Path(args[args.index("--canon") + 1]) / "kernels.txt").read_text()
out = pathlib.Path("runtime/canon_auto_kernels.json")
if "--check" in args:
    sys.exit(0 if out.exists() and out.read_text() == want else 1)
out.parent.mkdir(exist_ok=True)
out.write_text(want)
print("refreshed")
"""

OS_TESTS = """#!/usr/bin/env bash
if [ -f FAIL ]; then
  echo "test_alpha.py                      3 passed, 0 failed"
  echo "test_beta.py                       1 passed, 2 failed"
  echo "AssertionError: beta broke"
  echo "TOTAL: 4 passed, 2 failed"; exit 1
fi
echo "test_alpha.py                      3 passed, 0 failed"
echo "TOTAL: 3 passed, 0 failed"
"""


def sh(*args, cwd=None, env=None):
    return subprocess.run(args, cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        gitcfg = self.tmp / "gitconfig"
        gitcfg.write_text("[user]\n\tname = Test\n\temail = test@example.invalid\n[init]\n\tdefaultBranch = main\n")
        bindir = self.tmp / "bin"
        bindir.mkdir()
        (bindir / "gh").write_text(FAKE_GH)
        (bindir / "gh").chmod(0o755)
        home = self.tmp / "home"
        home.mkdir()
        self.log = self.tmp / "gh.log"
        self.log.write_text("")
        self.alerts = self.tmp / "alerts"
        base = {k: v for k, v in os.environ.items()
                if not CRED.search(k) and not k.startswith(("GIT_CONFIG_", "GIT_ASKPASS", "SSH_"))}
        self.env = dict(base, GIT_CONFIG_GLOBAL=str(gitcfg), GIT_CONFIG_NOSYSTEM="1", HOME=str(home),
                        PATH=f"{bindir}:{os.environ['PATH']}", FAKE_LOG=str(self.log),
                        GIT_REMOTE_BASE="file://" + str(self.tmp / "gh"), AI_ALERTS=str(self.alerts),
                        DIGEST_WAIT="0", DIGEST_POLL="1")
        for k in ENGINE_INPUTS:
            if k not in ("AI_ALERTS", "GIT_REMOTE_BASE", "DIGEST_WAIT", "DIGEST_POLL"):  # set just above
                self.env.pop(k, None)

    def origin(self, repo, files):
        """bare origin at <tmp>/gh/<repo>.git with one commit of files; returns (origin, clone)"""
        origin = self.tmp / "gh" / f"{repo}.git"
        origin.parent.mkdir(parents=True, exist_ok=True)
        seed = self.tmp / "seed" / repo
        sh("git", "init", "-q", "--bare", str(origin), env=self.env)
        sh("git", "init", "-q", str(seed), env=self.env)
        for rel, text in files.items():
            (seed / rel).parent.mkdir(parents=True, exist_ok=True)
            (seed / rel).write_text(text)
        sh("git", "add", "-A", cwd=seed, env=self.env)
        sh("git", "commit", "-qm", "seed", cwd=seed, env=self.env)
        sh("git", "remote", "add", "origin", str(origin), cwd=seed, env=self.env)
        sh("git", "push", "-q", "-u", "origin", "main", "--tags", cwd=seed, env=self.env)
        clone = self.tmp / "work" / repo
        sh("git", "clone", "-q", str(origin), str(clone), env=self.env)
        return origin, clone

    def run_step(self, phase, steps, **extra):
        env = dict(self.env, STEPS=steps, **extra)
        if phase:
            env["PHASE"] = phase
        return subprocess.run(["bash", str(STEP)], env=env, capture_output=True, text=True)

    def alert_text(self):
        return self.alerts.read_text() if self.alerts.exists() else ""


class EnvIsolation(Base):
    """The tests' environment never carries an engine input from the shell that runs them."""

    SCRIPT_ONLY = {"HOME", "CLAUDE_CODE_OAUTH_TOKEN"}  # HOME is set above; the token matches CRED

    def test_every_input_the_step_reads_is_listed(self):
        read = set(re.findall(r"\$\{([A-Z][A-Z0-9_]*)[:?]", STEP.read_text()))
        self.assertEqual(read - self.SCRIPT_ONLY - set(ENGINE_INPUTS), set(),
                         "add these to ENGINE_INPUTS so setUp drops them")

    def test_inputs_set_in_the_shell_do_not_reach_the_tests(self):
        leaked = {k: "/leaked-from-the-shell" for k in ENGINE_INPUTS}
        saved = {k: os.environ.get(k) for k in leaked}
        os.environ.update(leaked)
        try:
            self.setUp()
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        self.assertEqual({k for k, v in self.env.items() if v == "/leaked-from-the-shell"}, set())


class Release(Base):
    def canon(self, change_after_tag):
        origin, _ = self.origin("jdhart81/viridis-canon", {"os/core.json": '{"function_order": ["a"]}\n', "README.md": "x\n"})
        seed = self.tmp / "seed" / "jdhart81/viridis-canon"
        sh("git", "tag", "canon-v2026.11.14", cwd=seed, env=self.env)
        if change_after_tag == "kernel":
            (seed / "os" / "core.json").write_text('{"function_order": ["a", "b"]}\n')
        else:
            (seed / "README.md").write_text("y\n")
        sh("git", "commit", "-qam", "two", cwd=seed, env=self.env)
        sh("git", "push", "-q", "origin", "main", "--tags", cwd=seed, env=self.env)
        clone = self.tmp / "canon"
        sh("git", "clone", "-q", str(origin), str(clone), env=self.env)
        return clone

    def test_release_published_when_live_kernels_changed(self):
        out = self.run_step("fetch", "R", CANON=str(self.canon("kernel")), FAKE_LATEST="canon-v2026.11.14",
                            FAKE_ASSETS="os-bundle-canon-v2026.11.14.DIGEST")
        self.assertEqual(out.returncode, 0, out.stderr)
        today = datetime.datetime.now(datetime.timezone.utc).strftime("canon-v%Y.%m.%d")
        self.assertIn(f"created {today}", self.log.read_text())

    def test_no_release_when_only_other_files_changed(self):
        out = self.run_step("fetch", "R", CANON=str(self.canon("readme")), FAKE_LATEST="canon-v2026.11.14",
                            FAKE_ASSETS="os-bundle-canon-v2026.11.14.DIGEST")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn("release create", self.log.read_text())
        self.assertEqual(self.alert_text(), "")

    def test_existing_release_tag_is_never_overwritten(self):
        today = datetime.datetime.now(datetime.timezone.utc).strftime("canon-v%Y.%m.%d")
        out = self.run_step("fetch", "R", CANON=str(self.canon("kernel")), FAKE_LATEST="canon-v2026.11.14",
                            FAKE_EXISTING=today, FAKE_ASSETS="os-bundle-canon-v2026.11.14.DIGEST")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn("release create", self.log.read_text())
        self.assertIn("already exists", out.stdout)

    def test_release_without_digest_raises_an_alert(self):
        out = self.run_step("fetch", "R", CANON=str(self.canon("readme")), FAKE_LATEST="canon-v2026.11.14",
                            FAKE_ASSETS="os-bundle-canon-v2026.11.14.tar.gz")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("has no bundle DIGEST", self.alert_text())


class Sweep(Base):
    def run_sweep(self, checks, hours_old, **extra):
        created = "2026-11-17T00:00:00Z"
        now = int(datetime.datetime(2026, 11, 17, tzinfo=datetime.timezone.utc).timestamp()) + hours_old * 3600
        if not hasattr(self, "canon_dir"):
            _, self.canon_dir = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        return self.run_step("fetch", "A", CANON=str(self.canon_dir), FAKE_PRS=f"7 {created}", FAKE_CHECKS=checks,
                             NOW_EPOCH=str(now), **extra)

    def test_green_pr_is_merged(self):
        out = self.run_sweep("SUCCESS", 1)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("merged 7", self.log.read_text())
        self.assertEqual(self.alert_text(), "")

    CANON_MERGE = "gh pr merge 7 -R jdhart81/viridis-canon"   # the fake gh lists PR 7 on every repo; I3 is about the canon

    def held_sweep(self, statement, **extra):  # I3: a green canon auto-intake PR against the frozen research excerpt
        research = self.tmp / "research"
        (research / "index").mkdir(parents=True)
        shutil.copy(ROOT / "tests" / "fixtures" / "auto_intake" / "premise_hold" / "certified_index.json",
                    research / "index" / "certified.json")
        now = datetime.datetime(2026, 12, 9, 12, tzinfo=datetime.timezone.utc)
        return subprocess.run(["bash", str(STEP)], capture_output=True, text=True, env=dict(
            self.env, PHASE="fetch", STEPS="A", CANON=str(ROOT), RESEARCH=str(research),
            FAKE_PRS=f"7 {(now - datetime.timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')}", FAKE_CHECKS="SUCCESS",
            FAKE_HEAD=f"auto-intake/{statement}", NOW_EPOCH=str(int(now.timestamp())), **extra))

    def test_green_pr_for_a_premise_contradicted_statement_is_never_merged(self):  # I3
        decisions = self.tmp / "decisions"
        out = self.held_sweep("P7.HabitatThreshold", AI_DECISIONS=str(decisions))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn(self.CANON_MERGE, self.log.read_text())
        line = decisions.read_text()
        for part in ("HELD_PREMISE_CONTRADICTED P7.HabitatThreshold", "| rule: I3", "| rollback: ", "PR #7 left open"):
            self.assertIn(part, line)
        self.assertEqual(self.alert_text(), "")

    def test_a_hold_is_an_alert_when_the_engine_has_no_decision_log(self):  # I3: never silent
        out = self.held_sweep("P7.HabitatThreshold")
        self.assertNotIn(self.CANON_MERGE, self.log.read_text())
        self.assertIn("HELD_PREMISE_CONTRADICTED P7.HabitatThreshold", self.alert_text())

    def test_green_pr_without_a_contradicted_premise_still_merges(self):  # I3 does not block P6.SingleFailureRobust
        out = self.held_sweep("P6.SingleFailureRobust", AI_DECISIONS=str(self.tmp / "decisions"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(self.CANON_MERGE, self.log.read_text())
        self.assertFalse((self.tmp / "decisions").exists())

    def test_red_pr_raises_an_alert_and_is_not_merged(self):
        out = self.run_sweep("FAILURE,SUCCESS", 1)
        self.assertNotIn("merged 7", self.log.read_text())
        self.assertIn("failing checks", self.alert_text())

    LINK = "https://github.com/jdhart81/viridis-canon/actions/runs/4658/job/1424"

    def test_cancelled_check_is_rerun_once_not_alerted(self):  # AI-13 (canon PR #224, 2026-12-01..04)
        out = self.run_sweep("CANCELLED,SUCCESS", 30, FAKE_CHECK_LINKS=self.LINK, FAKE_RUN_ATTEMPT="1")
        self.assertEqual(out.returncode, 0, out.stderr)
        log = self.log.read_text()
        self.assertIn("rerun 4658", log)
        self.assertNotIn("merged 7", log)
        self.assertEqual(self.alert_text(), "")

    def test_second_stall_after_a_rerun_alerts(self):  # AI-13
        self.run_sweep("TIMED_OUT,SUCCESS", 30, FAKE_CHECK_LINKS=self.LINK, FAKE_RUN_ATTEMPT="2")
        self.assertNotIn("rerun 4658", self.log.read_text())
        self.assertIn("cancelled or timed out again after a re-run", self.alert_text())

    def test_real_failure_beside_a_cancel_is_not_rerun(self):  # AI-13
        self.run_sweep("CANCELLED,FAILURE,SUCCESS", 1, FAKE_CHECK_LINKS=self.LINK)
        self.assertNotIn("rerun", self.log.read_text())
        self.assertIn("failing checks", self.alert_text())

    def test_pr_with_no_checks_alerts_once_stalled(self):
        self.run_sweep("", 2)
        self.assertEqual(self.alert_text(), "", "young PR without checks should only wait")
        self.run_sweep("", 13)
        self.assertIn("no checks have run", self.alert_text())

    def test_checks_the_token_cannot_read_are_named_at_once(self):  # AI-12 (site PR #82, 2026-11-27..30)
        self.run_sweep("", 1, FAKE_API_DENIED="1")
        text = self.alert_text()
        self.assertIn("cannot read the checks on jdhart81/viridis-canon#7", text)
        self.assertIn("Resource not accessible by personal access token", text)
        self.assertIn("Actions: Read and Commit statuses: Read", text)
        self.assertNotIn("merged 7", self.log.read_text())

    def test_green_rest_checks_merge_when_the_rollup_is_empty(self):  # AI-12
        self.run_sweep("", 1, FAKE_API_STATES="SUCCESS")
        self.assertIn("merged 7", self.log.read_text())
        self.assertEqual(self.alert_text(), "")

    def test_private_repo_checks_are_read_from_workflow_runs(self):  # AI-12: a fine-grained token has no "Checks"
        self.run_sweep("", 1, FAKE_CHECKRUNS_DENIED="1", FAKE_RUN_STATES="SUCCESS")
        self.assertIn("merged 7", self.log.read_text())
        self.assertEqual(self.alert_text(), "")

    def test_red_workflow_runs_never_merge(self):  # AI-12
        self.run_sweep("", 1, FAKE_CHECKRUNS_DENIED="1", FAKE_RUN_STATES="FAILURE,SUCCESS")
        self.assertNotIn("merged 7", self.log.read_text())
        self.assertIn("failing checks", self.alert_text())

    def test_red_rest_checks_never_merge(self):  # AI-12
        self.run_sweep("", 1, FAKE_API_STATES="FAILURE,SUCCESS")
        self.assertNotIn("merged 7", self.log.read_text())
        self.assertIn("failing checks", self.alert_text())

    def test_pending_checks_alert_once_stalled(self):
        self.run_sweep("PENDING", 30)
        self.assertIn("waited 30h", self.alert_text())


class Phases(Base):
    def test_without_phase_only_sweep_and_release_run(self):
        _, canon = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        out = self.run_step(None, "A R B S C D", CANON=str(canon))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("without PHASE", self.alert_text())
        self.assertNotIn("VIRIDISOS", out.stderr)  # B never started

    def test_build_refuses_with_a_token_in_its_environment(self):
        _, canon = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        for var in ("GH_TOKEN", "AUTO_INTAKE_TOKEN", "RECORD_SECRET"):
            out = self.run_step("build", "D", CANON=str(canon), AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"),
                                **{var: "x"})
            self.assertEqual(out.returncode, 3, var)
            self.assertIn("credentials in its environment", out.stdout)

    def test_build_refuses_when_a_checkout_stores_credentials(self):
        _, canon = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        sh("git", "config", "http.https://github.com/.extraheader", "AUTHORIZATION: basic x", cwd=canon, env=self.env)
        out = self.run_step("build", "D", CANON=str(canon), AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"))
        self.assertEqual(out.returncode, 3)
        self.assertIn("stores git credentials", out.stdout)

    def test_build_refuses_a_linked_worktree_whose_shared_config_holds_credentials(self):
        _, canon = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        sh("git", "config", "http.https://github.com/.extraheader", "AUTHORIZATION: basic x", cwd=canon, env=self.env)
        wt = self.tmp / "worktree"
        sh("git", "worktree", "add", "-q", "--detach", str(wt), cwd=canon, env=self.env)
        self.assertTrue((wt / ".git").is_file())
        out = self.run_step("build", "D", CANON=str(wt), AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"))
        self.assertEqual(out.returncode, 3)
        self.assertIn("stores git credentials", out.stdout)

    def test_build_refuses_a_token_in_a_remote_url(self):
        _, canon = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        sh("git", "remote", "set-url", "origin", "https://x-access-token:abc@github.com/a/b.git", cwd=canon, env=self.env)
        out = self.run_step("build", "D", CANON=str(canon), AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"))
        self.assertEqual(out.returncode, 3)

    def test_build_refuses_when_gh_is_logged_in(self):
        _, canon = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        hosts = Path(self.env["HOME"]) / ".config" / "gh" / "hosts.yml"
        hosts.parent.mkdir(parents=True)
        hosts.write_text("github.com: {}\n")
        out = self.run_step("build", "D", CANON=str(canon), AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"))
        self.assertEqual(out.returncode, 3)


class Site(Base):
    TAG = "canon-v2026.11.14"

    def setup_site(self, pinned, script=SYNC):
        _, canon = self.origin("jdhart81/viridis-canon", {"README.md": "x\n"})
        files = {"os-bundle/pin": pinned + "\n", "app.txt": "app\n"}
        if script is not None:
            files["scripts/sync-canon-bundle.sh"] = script
        origin, site = self.origin("jdhart81/viridis-conservation-app", files)
        if script is not None:
            (site / "scripts" / "sync-canon-bundle.sh").chmod(0o755)
        return canon, origin, site

    def three_phases(self, canon, site, assets):
        common = dict(CANON=str(canon), SITE=str(site), AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"),
                      FAKE_LATEST=self.TAG, FAKE_ASSETS=assets)
        outs = [self.run_step(p, "S", **common) for p in ("fetch", "build", "publish")]
        for o in outs:
            self.assertEqual(o.returncode, 0, o.stdout + o.stderr)
        return outs

    def test_site_moves_to_released_bundle_with_digest_on_a_branch(self):
        canon, origin, site = self.setup_site("canon-v2026.11.13")
        self.three_phases(canon, site, f"os-bundle-{self.TAG}.tar.gz os-bundle-{self.TAG}.DIGEST")
        log = self.log.read_text()
        self.assertIn("pr-created", log)
        self.assertIn(f"title: Auto-intake: take canon bundle {self.TAG}", log)
        branches = sh("git", "branch", "--list", "--format=%(refname:short)", cwd=origin, env=self.env).split()
        self.assertIn(f"auto-intake/site-{self.TAG}", branches)
        self.assertEqual(sh("git", "show", "main:os-bundle/pin", cwd=origin, env=self.env).strip(), "canon-v2026.11.13")
        self.assertEqual(sh("git", "show", f"auto-intake/site-{self.TAG}:os-bundle/pin", cwd=origin, env=self.env).strip(), self.TAG)

    def test_site_waits_while_release_has_no_digest(self):
        canon, _, site = self.setup_site("canon-v2026.11.13")
        outs = self.three_phases(canon, site, f"os-bundle-{self.TAG}.tar.gz")
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("site stays pinned", outs[1].stdout)

    # S4 (2026-12-06 brief): each night's new release was checked ~20 s before os-bundle attached its
    # DIGEST, and the step never fell back, so the site sat on canon-v2026.11.26 for 10 days.
    NEW, OLD, OLDER = "canon-v2026.12.06", "canon-v2026.12.05", "canon-v2026.11.26"

    def s4(self, pinned, **fake):
        canon, origin, site = self.setup_site(pinned)
        common = dict(CANON=str(canon), SITE=str(site), AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"),
                      FAKE_LATEST=self.NEW, FAKE_RELEASES=f"{self.NEW} {self.OLD} {self.OLDER}", **fake)
        outs = [self.run_step(p, "S", **common) for p in ("fetch", "build", "publish")]
        for o in outs:
            self.assertEqual(o.returncode, 0, o.stdout + o.stderr)
        return origin, outs

    def pinned_on_branch(self, origin, tag):
        return sh("git", "show", f"auto-intake/site-{tag}:os-bundle/pin", cwd=origin, env=self.env).strip()

    def test_s4_waits_for_a_digest_that_lands_shortly(self):
        origin, outs = self.s4(self.OLDER, FAKE_DIGEST_AFTER="3", DIGEST_WAIT="5")
        self.assertIn(f"release {self.NEW} got its DIGEST after", outs[0].stdout + outs[0].stderr)
        self.assertEqual(self.pinned_on_branch(origin, self.NEW), self.NEW)
        self.assertEqual(self.alert_text(), "")   # a wait that worked is not a problem

    # 2026-12-28: canon-v2026.12.28 got its DIGEST 327 s after it was published, the step gave up at
    # 120 s, and the site stayed a night behind with one quiet log line.
    SLOWEST_SEEN = 327          # seconds; the other 23 releases up to that day took 18 to 56
    ENGINE_FETCH_STEP = 15 * 60  # viridis-engine nightly.yml, "auto-intake fetch" timeout-minutes
    REST_OF_FETCH = 2 * 60      # everything else in that step; 11 s on 2026-12-28, 40 s on 2026-12-27 with the wait

    def test_s4_default_wait_covers_the_slowest_release_and_fits_the_engine_step(self):
        text = STEP.read_text()
        wait = int(re.search(r'^DIGEST_WAIT="\$\{DIGEST_WAIT:-(\d+)\}"', text, re.M).group(1))
        poll = int(re.search(r'^DIGEST_POLL="\$\{DIGEST_POLL:-(\d+)\}"', text, re.M).group(1))
        self.assertGreater(wait, 1.5 * self.SLOWEST_SEEN)
        self.assertLessEqual(wait + poll + self.REST_OF_FETCH, self.ENGINE_FETCH_STEP)

    def test_s4_wait_is_wall_clock_so_slow_gh_calls_cannot_stretch_it(self):
        start = time.monotonic()
        _, outs = self.s4(self.OLDER, FAKE_DIGESTED=f"{self.OLD} {self.OLDER}", FAKE_VIEW_SLEEP="2",
                          DIGEST_WAIT="3", DIGEST_POLL="1")
        asked = self.log.read_text().count(f"gh release view {self.NEW} ")
        self.assertLessEqual(asked, 2, "each check took 2 s, so a 3 s wait has room for two")
        self.assertLess(time.monotonic() - start, 30)

    def test_s4_last_nap_is_cut_to_the_time_left(self):
        start = time.monotonic()
        self.s4(self.OLDER, FAKE_DIGESTED=f"{self.OLD} {self.OLDER}", DIGEST_WAIT="1", DIGEST_POLL="60")
        self.assertLess(time.monotonic() - start, 30)

    def test_s4_fallback_is_loud(self):
        self.s4(self.OLDER, FAKE_DIGESTED=f"{self.OLD} {self.OLDER}")
        lines = [ln for ln in self.alert_text().splitlines() if "DIGEST" in ln]
        self.assertEqual(len(lines), 1, self.alert_text())
        self.assertIn(self.NEW, lines[0])
        self.assertIn(f"using {self.OLD}", lines[0])
        # the ALERT must not leak into the chosen tag, which is the function's stdout
        self.assertEqual((self.tmp / "in" / "latest-release").read_text(), self.OLD + "\n")

    def test_s4_no_release_with_a_digest_is_loud(self):
        self.s4(self.OLDER, FAKE_DIGESTED="")
        self.assertIn(f"canon release {self.NEW} has no DIGEST", self.alert_text())
        self.assertFalse((self.tmp / "in" / "latest-release").exists())

    def test_s4_falls_back_to_the_newest_release_with_a_digest(self):
        origin, outs = self.s4(self.OLDER, FAKE_DIGESTED=f"{self.OLD} {self.OLDER}")
        self.assertIn(f"using {self.OLD}, the newest release that has one", outs[0].stdout + outs[0].stderr)
        self.assertEqual(self.pinned_on_branch(origin, self.OLD), self.OLD)
        self.assertIn(f"title: Auto-intake: take canon bundle {self.OLD}", self.log.read_text())

    def test_s4_never_takes_a_release_without_a_digest(self):
        _, outs = self.s4(self.OLDER, FAKE_DIGESTED="")
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("site stays pinned", "".join(o.stdout + o.stderr for o in outs))

    def test_s4_fallback_already_live_is_left_alone(self):
        _, outs = self.s4(self.OLD, FAKE_DIGESTED=f"{self.OLD} {self.OLDER}")
        self.assertNotIn("pr-created", self.log.read_text())

    def test_up_to_date_site_is_left_alone(self):
        canon, _, site = self.setup_site(self.TAG)
        self.three_phases(canon, site, f"os-bundle-{self.TAG}.DIGEST")
        self.assertNotIn("pr-created", self.log.read_text())

    def test_site_update_merged_after_checkout_is_not_redone_or_alerted(self):  # AI-11
        canon, origin, site = self.setup_site("canon-v2026.11.13")
        seed = self.tmp / "seed" / "jdhart81/viridis-conservation-app"
        (seed / "os-bundle" / "pin").write_text(self.TAG + "\n")
        sh("git", "commit", "-qam", "site update merged by the sweep", cwd=seed, env=self.env)
        sh("git", "push", "-q", "origin", "main", cwd=seed, env=self.env)
        outs = self.three_phases(canon, site, f"os-bundle-{self.TAG}.DIGEST")
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertEqual(self.alert_text(), "")
        self.assertIn(f"site already pins {self.TAG}", outs[1].stdout)

    def test_site_without_sync_script_is_left_alone(self):
        canon, _, site = self.setup_site("canon-v2026.11.13", script=None)
        outs = self.three_phases(canon, site, f"os-bundle-{self.TAG}.DIGEST")
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("no scripts/sync-canon-bundle.sh", outs[1].stdout)

    def test_site_with_an_online_only_sync_script_alerts(self):
        canon, _, site = self.setup_site("canon-v2026.11.13", script="#!/usr/bin/env bash\nexit 0\n")
        self.three_phases(canon, site, f"os-bundle-{self.TAG}.DIGEST")
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("CANON_ASSETS_DIR", self.alert_text())


    def test_sync_script_never_sees_the_claude_credential(self):
        spy = SYNC.replace("set -e\n", "set -e\nenv > \"$SPY\"\n")
        canon, _, site = self.setup_site("canon-v2026.11.13", script=spy)
        self.env.update(SPY=str(self.tmp / "spy-env"), CLAUDE_CODE_OAUTH_TOKEN="claude-secret")
        self.three_phases(canon, site, f"os-bundle-{self.TAG}.DIGEST")
        self.assertIn("pr-created", self.log.read_text())
        self.assertNotIn("claude-secret", (self.tmp / "spy-env").read_text())


class OsRefresh(Base):
    def setup_os(self, canon_kernels, os_kernels, fail=False):
        _, canon = self.origin("jdhart81/viridis-canon", {"kernels.txt": canon_kernels})
        files = {"tools/refresh_from_canon.py": REFRESH, "run_all_tests.sh": OS_TESTS,
                 "runtime/canon_auto_kernels.json": os_kernels}
        if fail:
            files["FAIL"] = "x\n"
        origin, vos = self.origin("jdhart81/viridisos", files)
        research = self.tmp / "research"
        research.mkdir(exist_ok=True)
        return canon, origin, vos, research

    def build(self, canon, vos, research):
        (self.tmp / "in").mkdir(exist_ok=True)
        (self.tmp / "in" / "open-heads").write_text("")
        out = self.run_step("build", "B", CANON=str(canon), VIRIDISOS=str(vos), RESEARCH=str(research),
                            AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return out

    def test_stale_viridisos_is_refreshed_on_a_branch(self):
        canon, _, vos, research = self.setup_os("k2\n", "k1\n")
        out = self.build(canon, vos, research)
        self.assertIn("prepared ViridisOS refresh auto-intake/os-refresh-", out.stdout)
        self.assertTrue((self.tmp / "out" / "viridisos" / "patch").read_text())
        self.assertEqual(self.alert_text(), "")

    def test_refresh_merged_after_checkout_is_not_redone_or_alerted(self):  # AI-11, 2026-11-23
        canon, origin, vos, research = self.setup_os("k2\n", "k1\n")
        seed = self.tmp / "seed" / "jdhart81/viridisos"
        (seed / "runtime" / "canon_auto_kernels.json").write_text("k2\n")
        sh("git", "commit", "-qam", "refresh merged by the sweep", cwd=seed, env=self.env)
        sh("git", "push", "-q", "origin", "main", cwd=seed, env=self.env)
        sh("git", "fetch", "-q", "origin", "main", cwd=vos, env=self.env)  # what fetch does; the tree stays old
        out = self.build(canon, vos, research)
        self.assertEqual(self.alert_text(), "")
        self.assertNotIn("ALERT", out.stdout)
        self.assertIn("ViridisOS already follows canon", out.stdout)
        self.assertFalse((self.tmp / "out" / "viridisos").exists())

    def test_failing_tests_are_named_and_shown(self):  # AI-11
        canon, _, vos, research = self.setup_os("k2\n", "k1\n", fail=True)
        out = self.build(canon, vos, research)
        self.assertIn("failed its tests (test_beta.py)", self.alert_text())
        self.assertIn("  | AssertionError: beta broke", out.stdout)
        self.assertNotIn("test_alpha.py", out.stdout.split("failing part")[1])
        self.assertFalse((self.tmp / "out" / "viridisos").exists())


CANON_CORE_STUB = """import json, sys
args = sys.argv[1:]
if args[:2] == ["auto-intake", "plan"]:
    print(json.dumps({"candidates": ["P10.InventoryPartition"], "held": [], "held_after_entry": []}))
elif args[:2] == ["auto-intake", "note"]:
    print("note")
else:
    sys.exit("stub: unexpected " + " ".join(args))
"""


class Draft(Base):  # AI-14 (2026-12-16: P10.InventoryPartition drafted nothing and the night read as clean)
    def build(self, draft_body):
        _, canon = self.origin("jdhart81/viridis-canon", {
            "canon_core/__init__.py": "", "canon_core/__main__.py": CANON_CORE_STUB,
            "os/research_statements.json": "{}\n"})
        _, vos = self.origin("jdhart81/viridisos", {"README": "x\n"})
        research = self.tmp / "research"
        research.mkdir(exist_ok=True)
        draft = self.tmp / "draft.sh"
        draft.write_text("#!/usr/bin/env bash\n" + draft_body)
        draft.chmod(0o755)
        (self.tmp / "in").mkdir(exist_ok=True)
        (self.tmp / "in" / "open-heads").write_text("")
        out = self.run_step("build", "C", CANON=str(canon), VIRIDISOS=str(vos), RESEARCH=str(research),
                            AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"), DRAFT=str(draft))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return out

    def test_a_draft_that_leaves_nothing_is_an_alert(self):
        out = self.build("exit 0\n")
        self.assertIn("the drafter left nothing for P10.InventoryPartition", self.alert_text())
        self.assertIn("ALERT: the drafter left nothing", out.stdout)
        self.assertFalse((self.tmp / "out" / "canon").exists())

    def test_a_failed_draft_is_reported_once(self):
        self.build("exit 1\n")
        text = self.alert_text()
        self.assertIn("draft for P10.InventoryPartition failed; nothing kept", text)
        self.assertNotIn("left nothing", text)

    def test_a_recorded_decline_is_not_an_alert(self):
        out = self.build('echo \'{"declined": true}\' > os/research_statements.json\n')
        self.assertEqual(self.alert_text(), "", out.stdout)
        self.assertIn("prepared the decline of P10.InventoryPartition", out.stdout)
        self.assertTrue((self.tmp / "out" / "canon" / "patch").read_text())


class Evidence(Base):  # N2: a night's test result reaches the nodes
    STUB = """import pathlib, sys
a = sys.argv
want = pathlib.Path(a[a.index("--index") + 1]).read_text()
out = pathlib.Path("os/evidence.json")
if a[2] == "check":
    sys.exit(0 if out.read_text() == want else 1)
out.write_text(want)
"""

    def build(self, have, want):
        _, canon = self.origin("jdhart81/viridis-canon", {
            "canon_core/__init__.py": "", "canon_core/__main__.py": self.STUB, "canon_core/nodes.py": "",
            "os/evidence.json": have})
        research = self.tmp / "research"
        (research / "index").mkdir(parents=True)
        (research / "index" / "certified.json").write_text(want)
        (self.tmp / "in").mkdir()
        (self.tmp / "in" / "open-heads").write_text("")
        out = self.run_step("build", "E", CANON=str(canon), RESEARCH=str(research),
                            AI_IN=str(self.tmp / "in"), AI_OUT=str(self.tmp / "out"))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertEqual(self.alert_text(), "", out.stdout)
        return self.tmp / "out" / "evidence"

    def test_new_evidence_is_prepared_on_its_own_branch(self):
        change = self.build("old\n", "new\n")
        self.assertRegex((change / "branch").read_text(), r"^auto-intake/evidence-[0-9a-f]{12}\n$")
        self.assertIn("+new", (change / "patch").read_text())

    def test_current_evidence_is_left_alone(self):
        self.assertFalse(self.build("same\n", "same\n").exists())


class Publish(Base):
    """The publish phase applies only patches inside the change's allowed paths (AI-9)."""
    CANON_FILES = {"os/research_statements.json": "{}\n", "os/core.json": "{}\n", "README.md": "x\n",
                   "canon_core/__init__.py": "\n", "research/old-kernel/runner.py": "print(1)\n"}

    def change(self, kind, repo, files, mutate, branch):
        origin, clone = self.origin(repo, files)
        mutate(clone)
        sh("git", "add", "-A", cwd=clone, env=self.env)
        out = self.tmp / "out" / kind
        out.mkdir(parents=True)
        (out / "branch").write_text(branch + "\n")
        (out / "patch").write_bytes(subprocess.run(["git", "diff", "--cached", "--binary", "HEAD"], cwd=clone,
                                                   env=self.env, check=True, capture_output=True).stdout)
        (out / "body").write_text("note from the build\n")
        return origin

    def publish(self, **extra):
        _, canon = self.origin("jdhart81/canon-runner-copy", {"README.md": "x\n"})
        out = self.run_step("publish", "", CANON=str(canon), AI_OUT=str(self.tmp / "out"), **extra)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return out

    def canon_change(self, mutate, branch="auto-intake/P3.CascadedRecovery"):
        return self.change("canon", "jdhart81/viridis-canon", self.CANON_FILES, mutate, branch)

    @staticmethod
    def write(root, rel, text="x\n"):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def entry(self, clone, extra=()):
        self.write(clone, "research/cascaded-recovery/runner.py", "print('k')\n")
        self.write(clone, "research/cascaded-recovery/proof/Main.lean", "theorem t : True := trivial\n")
        self.write(clone, "tests/test_os_auto_cascaded_recovery.py", "\n")
        self.write(clone, "os/research_statements.json", '{"P3": 1}\n')
        self.write(clone, "os/core.json", '{"a": 1}\n')
        self.write(clone, "README.md", "y\n")
        for rel in extra:
            self.write(clone, rel)

    def assert_refused(self, why):
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("refused the canon change", self.alert_text())
        self.assertIn(why, self.alert_text())

    def test_valid_entry_is_published_with_a_fixed_title(self):
        origin = self.canon_change(self.entry)
        self.publish()
        log = self.log.read_text()
        self.assertIn("title: Auto-intake: P3.CascadedRecovery → cascaded-recovery", log)
        self.assertIn("note from the build", log)
        self.assertIn("auto-intake/P3.CascadedRecovery",
                      sh("git", "branch", "--list", "--format=%(refname:short)", cwd=origin, env=self.env))
        msg = sh("git", "log", "-1", "--format=%s", "auto-intake/P3.CascadedRecovery", cwd=origin, env=self.env).strip()
        self.assertEqual(msg, "auto-intake: P3.CascadedRecovery enters as cascaded-recovery")
        self.assertEqual(self.alert_text(), "")

    def test_entry_with_the_regenerated_files_is_published(self):  # 2026-12-17: formalization.json was refused
        generated = ("formalization.yaml", "formalization.json", "docs/overview/index.html")
        self.canon_change(lambda c: self.entry(c, generated))
        self.publish()
        self.assertEqual(self.alert_text(), "")
        self.assertIn("pr-created", self.log.read_text())

    def test_every_file_the_entry_regenerates_is_allowed(self):
        """Each output of the generators apply runs (canon_core.auto_intake._regenerate) is in CANON_FIXED,
        so a new generated file cannot silently refuse every entry again."""
        fixed = set(re.search(r"^CANON_FIXED='([^']*)'", STEP.read_text(), re.M).group(1).split())
        outputs = {"README.md"}
        for tool in ("tools/build_formalization_yaml.py", "tools/build_overview.py"):
            for expr in re.findall(r"^OUT\w* = ROOT / (.+)$", (ROOT / tool).read_text(), re.M):
                outputs.add("/".join(re.findall(r'"([^"]+)"', expr)))
        self.assertIn("formalization.json", outputs)
        self.assertEqual(sorted(outputs - fixed), [])

    def test_decline_touching_only_the_ledger_is_published(self):
        self.canon_change(lambda c: self.write(c, "os/research_statements.json", '{"P3": "declined"}\n'))
        self.publish()
        self.assertIn("title: Auto-intake: P3.CascadedRecovery not entered", self.log.read_text())

    def test_workflow_file_is_refused(self):
        self.canon_change(lambda c: self.entry(c, [".github/workflows/x.yml"]))
        self.publish()
        self.assert_refused("touches .github/workflows/x.yml")

    def test_core_code_is_refused(self):
        self.canon_change(lambda c: self.entry(c, ["canon_core/evil.py"]))
        self.publish()
        self.assert_refused("touches canon_core/evil.py")

    def test_two_packages_are_refused(self):
        self.canon_change(lambda c: self.entry(c, ["research/second-one/runner.py"]))
        self.publish()
        self.assert_refused("more than one package")

    def test_mismatched_test_name_is_refused(self):
        self.canon_change(lambda c: self.entry(c, ["tests/test_os_auto_other.py"]))
        self.publish()
        self.assert_refused("touches tests/test_os_auto_other.py")

    def test_symlink_is_refused(self):
        def mutate(c):
            self.entry(c)
            os.symlink("/etc/passwd", c / "research" / "cascaded-recovery" / "link")
        self.canon_change(mutate)
        self.publish()
        self.assert_refused("symlink")

    def test_deletion_is_refused(self):
        self.canon_change(lambda c: (c / "research" / "old-kernel" / "runner.py").unlink())
        self.publish()
        self.assert_refused("deletions")

    def test_decline_touching_more_than_the_ledger_is_refused(self):
        def mutate(c):
            self.write(c, "os/research_statements.json", '{"P3": "declined"}\n')
            self.write(c, "README.md", "changed\n")
        self.canon_change(mutate)
        self.publish()
        self.assert_refused("only the ledger")

    def test_bad_branch_name_is_refused(self):
        self.canon_change(self.entry, branch="main")
        self.publish()
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("unusable branch name", self.alert_text())

    def test_viridisos_may_touch_only_the_kernel_file(self):
        self.change("viridisos", "jdhart81/viridisos", {"runtime/canon_auto_kernels.json": "{}\n", "run.py": "\n"},
                    lambda c: self.write(c, "run.py", "import os\n"), "auto-intake/os-refresh-abc1234")
        self.publish()
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("refused the viridisos change", self.alert_text())

    def evidence_change(self, mutate):
        self.change("evidence", "jdhart81/viridis-canon", dict(self.CANON_FILES, **{"os/evidence.json": "{}\n"}),
                    mutate, "auto-intake/evidence-0123456789ab")
        self.publish()

    def test_evidence_refresh_is_published(self):
        self.evidence_change(lambda c: self.write(c, "os/evidence.json", '{"a": 1}\n'))
        self.assertIn("title: Auto-intake: test evidence follows the research record", self.log.read_text())
        self.assertEqual(self.alert_text(), "")

    def test_evidence_refresh_may_touch_only_its_file(self):
        def mutate(c):
            self.write(c, "os/evidence.json", '{"a": 1}\n')
            self.write(c, "os/core.json", '{"a": 1}\n')
        self.evidence_change(mutate)
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("touches more than os/evidence.json", self.alert_text())

    def test_site_may_touch_only_the_bundle(self):
        self.change("site", "jdhart81/viridis-conservation-app", {"os-bundle/pin": "a\n", "package.json": "{}\n"},
                    lambda c: self.write(c, "package.json", '{"scripts": {}}\n'), "auto-intake/site-canon-v2026.11.14")
        self.publish(FAKE_ASSETS="os-bundle-canon-v2026.11.14.DIGEST")
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("outside os-bundle/", self.alert_text())

    def test_build_output_with_a_symlink_publishes_nothing(self):
        self.canon_change(self.entry)
        os.symlink("/etc/passwd", self.tmp / "out" / "canon" / "extra")
        self.publish()
        self.assertNotIn("pr-created", self.log.read_text())
        self.assertIn("holds a symlink", self.alert_text())


class Script(unittest.TestCase):
    def test_script_parses(self):
        subprocess.run(["bash", "-n", str(STEP)], check=True)


if __name__ == "__main__":
    unittest.main()
