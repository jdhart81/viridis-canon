#!/usr/bin/env python3
"""Text gate for submitted Lean files. Pure Python, stdlib only; runs before any Lean.

--- L4 ---
A file passes only if all of these hold (comments and string contents are
blanked first with the dataset's own scorer/lean_text.strip, so a word inside
a comment or a string never counts):
G1  Outside target proof bodies and added helpers, the file equals the task's
    challenge: every whitespace-normalised non-theorem declaration of the
    challenge (def, structure, instance, ...) is present unchanged, and the
    other top-level commands (`import`, `open`, `set_option`,
    `namespace`/`section`/`end`, `variable`, `universe`, `attribute`,
    `#print`, ...) contain exactly the challenge's sequence, in order. Nothing
    may precede the first command. Widened from the brief, because two
    certified reference proofs need it: added helper scaffolding is allowed,
    namely `section`/`end` blocks of helpers (with `variable`, `open`, `omit`,
    `include` inside them) and `open ... in` before a helper; no target
    theorem may sit inside such scaffolding. Added helpers may be `theorem`/`lemma`/`example`, or
    (widened from the brief, because two certified reference proofs need it)
    a `def`/`abbrev`/`structure`/`inductive` whose name occurs nowhere in the
    challenge, or an `instance` whose type mentions such a fresh helper. Such
    helpers cannot shadow or re-interpret anything a target statement says.
G2  No banned token anywhere (BANNED plus the scorer's FORBIDDEN_TOKENS), except
    inside top-level commands or declarations that are exact copies of the
    challenge's own (ELB-128's challenge ends with `#print axioms` lines).
G3  No `open`/`export` of `Lean` or a `Lean.*` namespace.
G4  Every `set_option` (top level or `... in`) also appears in the challenge,
    with one exception: `set_option linter.<name> false`, which only silences
    warnings (two certified reference proofs add such lines).
G5  Inside a theorem or lemma, no line after the header starts at column 0, and
    no indented line starts a declaration or command (`def`, `instance`,
    `attribute`, `@[...]`, `namespace`, ...), so nothing can hide inside a proof.
"""
from __future__ import annotations

import re
from collections import Counter

BANNED = ("run_tac", "run_cmd", "run_elab", "run_meta", "#eval", "#print", "#exit", "#check", "IO",
          "unsafe", "implemented_by", "extern", "initialize", "builtin_initialize",
          "Lean.Elab", "Lean.Meta", "Lean.Compiler",
          # beyond the brief: other ways to run or register meta code
          "by_elab", "simproc", "dsimproc", "simproc_decl", "dsimproc_decl", "elab_rules", "notation3",
          "declare_syntax_cat", "binder_predicate", "register_simp_attr", "register_option", "Lean.Parser")
HASH_CMD = re.compile(r"(?<![\w'])#[A-Za-z_][\w]*")          # every `#command`
SET_OPTION = re.compile(r"(?<![\w'.])set_option\s+([^\s]+)\s+([^\s]+)")
OPEN_CMD = re.compile(r"(?<![\w'.])(?:open|export)\b([^\n]*)")
LINTER_OFF = re.compile(r"^linter\.[\w.]+$")
NESTED_CMD = re.compile(r"^(?:@\[|(?:private|protected|noncomputable|partial|unsafe|nonrec)\s|"
                        r"(?:theorem|lemma|def|abbrev|structure|instance|inductive|class|axiom|opaque|example|"
                        r"attribute|namespace|section|end|universe|variable|mutual|deriving|omit|include|"
                        r"import|initialize|syntax|macro|elab|notation|infix|infixl|infixr|prefix|postfix)\b)")


def _tok_re(tok: str) -> re.Pattern:
    return re.compile(r"(?<![\w'])" + re.escape(tok) + r"(?![\w'!?])")


def units(code: str, lt) -> tuple[str, list[dict]]:
    """Split stripped code into top-level units. Returns (prefix, units)."""
    starts = sorted({m.start() for m in lt._DECL_RE.finditer(code)} | {m.start() for m in lt._CMD_RE.finditer(code)})
    if not starts:
        return code, []
    out = []
    for a, b in zip(starts, starts[1:] + [len(code)]):
        chunk = code[a:b]
        m = lt._DECL_RE.match(chunk)
        if m:
            out.append({"kind": m.group(1), "decl": True, "text": chunk, "start": a, "end": b, "head_end": m.end()})
        else:
            word = "noncomputable section" if chunk.startswith("noncomputable section") else chunk.split(None, 1)[0]
            out.append({"kind": word, "decl": False, "text": chunk, "start": a, "end": b, "head_end": 0})
    return code[:starts[0]], out


def _is_linter_off(norm: str) -> bool:
    m = re.match(r"^set_option (\S+) (\S+)$", norm)
    return bool(m and LINTER_OFF.match(m.group(1)) and m.group(2) == "false")


FRESH_KINDS = ("def", "abbrev", "structure", "inductive")
IDENT = re.compile(r"[A-Za-z_][\w'!?]*")


def _helper_reasons(us: list[dict], added: Counter, ccode: str, lt) -> list[str]:
    """G1 for declarations that are not in the challenge."""
    ctoks = set(IDENT.findall(ccode))
    norm = lt.normalize
    extra = [u for u in us if u["decl"] and u["kind"] not in ("theorem", "lemma")
             and added[(u["kind"], norm(u["text"]))] > 0]
    fresh: set[str] = set()
    out: list[str] = []
    for u in extra:
        if u["kind"] in FRESH_KINDS:
            m = lt._NAME_RE.match(u["text"][u["head_end"]:])
            name = m.group(1).split(".")[-1] if m else ""
            if not name or name in ctoks:
                out.append(f"adds a {u['kind']} whose name is not new to the challenge: {norm(u['text'])[:80]}")
            else:
                fresh.add(name)
    for u in extra:
        head = u["text"][:u["head_end"]]
        is_instance = u["kind"] == "instance" or re.search(r"@\[[^\]]*\binstance\b", head)
        if u["kind"] in FRESH_KINDS and not is_instance:
            continue
        if u["kind"] == "example":
            continue
        if is_instance:
            rest = u["text"][u["head_end"]:]
            typ = rest[:lt._proof_start(rest)]
            if not (set(IDENT.findall(typ)) & fresh):
                out.append(f"adds an instance that does not mention a new helper: {norm(u['text'])[:80]}")
            continue
        out.append(f"adds a {u['kind']} that is not in the challenge: {norm(u['text'])[:80]}")
    return out


def _command_reasons(us: list[dict], cseq: list[str], text: str, task: dict, lt) -> list[str]:
    """G1 for top-level commands: the challenge's sequence, plus only helper scaffolding."""
    norm = lt.normalize
    qual = iter(d.qualname for d in lt.declarations(text))
    targets = set(task["targets"])
    out: list[str] = []
    i = 0                      # next challenge command to match
    extra_sections: list[str] = []
    open_in_pending = False
    for u in us:
        t = norm(u["text"])
        if u["decl"]:
            q = next(qual, "")
            if q in targets and (extra_sections or open_in_pending):
                out.append(f"target {q} sits inside added helper scaffolding (section, variable or open ... in)")
            open_in_pending = False
            continue
        if _is_linter_off(t):
            continue
        if i < len(cseq) and t == cseq[i]:
            if extra_sections:
                out.append(f"challenge command `{t[:60]}` appears inside an added section")
            i += 1
            open_in_pending = False
            continue
        word = u["kind"]
        if word == "section" or word == "noncomputable section":
            extra_sections.append(t.split()[-1] if len(t.split()) > (2 if word != "section" else 1) else "")
        elif word == "end" and extra_sections:
            name = t.split()[1] if len(t.split()) > 1 else ""
            if name != extra_sections[-1]:
                out.append(f"`{t[:60]}` does not close the added section `{extra_sections[-1]}`")
            extra_sections.pop()
        elif word == "open" and re.search(r"(?<![\w'.])in$", t):
            open_in_pending = True
        elif word in ("variable", "open", "omit", "include") and extra_sections:
            pass
        else:
            out.append(f"adds a top-level command that is not in the challenge: `{t[:80]}`")
    if i < len(cseq):
        out.append(f"drops or changes a challenge command: `{cseq[i][:80]}`")
    if extra_sections:
        out.append("an added section is never closed")
    return out


def gate_file(task: dict, text: str, lt, forbidden: tuple[str, ...] = ()) -> list[str]:
    """L4. Return the reasons this file is rejected ([] = passes)."""
    reasons: list[str] = []
    code = lt.strip(text)
    ccode = lt.strip(task["challenge"])
    prefix, us = units(code, lt)
    _, cus = units(ccode, lt)
    norm = lt.normalize
    if prefix.strip():
        reasons.append("text before the first command")

    # G1: non-theorem declarations (multiset) and the command sequence.
    def decls(xs):
        return Counter((u["kind"], norm(u["text"])) for u in xs if u["decl"] and u["kind"] not in ("theorem", "lemma"))

    have, need = decls(us), decls(cus)
    for (kind, t), n in (need - have).items():
        reasons.append(f"changes or drops a challenge {kind}: {t[:80]}")
    reasons += _helper_reasons(us, have - need, ccode, lt)
    cseq = [norm(u["text"]) for u in cus if not u["decl"] and not _is_linter_off(norm(u["text"]))]
    reasons += _command_reasons(us, cseq, text, task, lt)

    # Spans that are verified copies of the challenge: G2 does not look inside them.
    cset = set(cseq) | {t for _, t in need}
    exempt = [(u["start"], u["end"]) for u in us
              if (not u["decl"] or u["kind"] not in ("theorem", "lemma")) and norm(u["text"]) in cset]

    def live(pos: int) -> bool:
        return not any(a <= pos < b for a, b in exempt)

    def line(pos: int) -> int:
        return code.count("\n", 0, pos) + 1

    # G2: banned tokens.
    for tok in dict.fromkeys(BANNED + tuple(forbidden)):
        hits = [line(m.start()) for m in _tok_re(tok).finditer(code) if live(m.start())]
        if tok == "skipKernelTC":
            hits += [line(m.start()) for m in re.finditer("skipKernelTC", code) if live(m.start())]
        if hits:
            reasons.append(f"uses `{tok}` (line {sorted(set(hits))[0]})")
    for m in HASH_CMD.finditer(code):
        if live(m.start()) and m.group(0) not in BANNED:
            reasons.append(f"uses `{m.group(0)}` (line {line(m.start())})")

    # G3: open Lean.
    for m in OPEN_CMD.finditer(code):
        if not live(m.start()):
            continue
        rest = re.split(r"(?<![\w'.])in(?![\w'!?])", m.group(1))[0]
        names = re.findall(r"[A-Za-z_][\w'.]*", rest)
        if any(n == "Lean" or n.startswith(("Lean.", "_root_.Lean")) for n in names):
            reasons.append(f"opens the Lean namespace (line {line(m.start())})")

    # G4: set_option.
    allowed = {f"{a} {b}" for a, b in SET_OPTION.findall(ccode)}
    for m in SET_OPTION.finditer(code):
        opt = f"{m.group(1)} {m.group(2)}"
        if opt not in allowed and not (LINTER_OFF.match(m.group(1)) and m.group(2) == "false"):
            reasons.append(f"set_option not in the challenge: `{opt}` (line {line(m.start())})")

    # G5: nothing hidden inside a theorem or lemma.
    for u in us:
        if u["kind"] not in ("theorem", "lemma"):
            continue
        head_line = u["text"][:u["head_end"]].count("\n")
        for k, ln in enumerate(u["text"].split("\n")):
            if k <= head_line or not ln.strip():
                continue
            pos = u["start"] + sum(len(x) + 1 for x in u["text"].split("\n")[:k])
            if not ln[0].isspace():
                reasons.append(f"line {line(pos)}: inside a theorem, indent every line after the first")
            elif NESTED_CMD.match(ln.strip()):
                reasons.append(f"line {line(pos)}: a declaration or command inside a theorem")
    return list(dict.fromkeys(reasons))
