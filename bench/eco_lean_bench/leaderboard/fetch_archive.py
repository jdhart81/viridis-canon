#!/usr/bin/env python3
"""Fetch and unpack a submission archive under the L6 rules. No Lean, no shell.

    python3 -I fetch_archive.py --submission submission.json --out vetted/

--- L6 ---
An archive is a zip or a tar.gz of at most 25 MB with at most 500 members.
Every file is named ELB-*.lean, at the top level or inside one folder (all in
the same folder). No symlinks or other special members, no absolute paths, no
`..`. A file named result.json is ignored (L1: only the workflow's own kernel
run is ever listed). Allowed sources:
  - GitHub issue attachments  https://github.com/user-attachments/files/<id>/<name>
  - github.com, pinned        https://github.com/<o>/<r>/(blob|raw)/<40-hex sha>/<path>
                              https://github.com/<o>/<r>/archive/<40-hex sha>.(zip|tar.gz)
  - huggingface.co, pinned    https://huggingface.co/[datasets/|spaces/]<o>/<r>/(resolve|blob)/<40-hex sha>/<path>
Redirects are followed only to GitHub and Hugging Face download hosts.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import read_json, sha256, write_json  # noqa: E402

MAX_BYTES = 25 * 1024 * 1024
MAX_MEMBERS = 500
MAX_FILE_BYTES = 4 * 1024 * 1024        # one .lean file
MAX_TOTAL_BYTES = 60 * 1024 * 1024      # all unpacked files together (zip bombs)
NAME_RE = re.compile(r"^ELB-[A-Za-z0-9][A-Za-z0-9.\-]*\.lean$")
IGNORED = ("result.json",)
SHA = r"[0-9a-f]{40}"
SEG = r"[A-Za-z0-9_.\-]+"
SOURCES = (
    ("github-attachment", re.compile(r"^https://github\.com/user-attachments/files/\d+/[^/?#]+$")),
    ("github-pinned", re.compile(rf"^https://github\.com/{SEG}/{SEG}/(?:blob|raw)/{SHA}/[^?#]+$")),
    ("github-archive", re.compile(rf"^https://github\.com/{SEG}/{SEG}/archive/{SHA}\.(?:zip|tar\.gz)$")),
    ("huggingface-pinned",
     re.compile(rf"^https://huggingface\.co/(?:datasets/|spaces/)?{SEG}/{SEG}/(?:resolve|blob)/{SHA}/[^?#]+$")),
)
REDIRECT_HOSTS = re.compile(r"^(?:github\.com|codeload\.github\.com|objects\.githubusercontent\.com"
                            r"|github-production-user-asset-[a-z0-9]+\.s3\.amazonaws\.com"
                            r"|[a-z0-9.-]+\.githubusercontent\.com|huggingface\.co|[a-z0-9.-]+\.hf\.co)$")


class ArchiveError(Exception):
    pass


def source_kind(url: str) -> str:
    """The allowed source this URL belongs to, or raise ArchiveError."""
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or p.username or p.password or p.port or "%2e" in url.lower() or "/../" in url:
        raise ArchiveError("the archive link must be a plain https link")
    for kind, pat in SOURCES:
        if pat.match(url):
            return kind
    raise ArchiveError("archive link is not from an allowed source: attach the file to the issue, or link a "
                       "github.com or huggingface.co file pinned to a 40-character commit SHA")


def direct_url(url: str) -> str:
    """Pinned blob pages -> the raw file."""
    url = re.sub(r"^(https://github\.com/[^/]+/[^/]+)/blob/", r"\1/raw/", url)
    return re.sub(r"^(https://huggingface\.co/.+?)/blob/", r"\1/resolve/", url)


class _Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        p = urllib.parse.urlsplit(newurl)
        if p.scheme != "https" or not REDIRECT_HOSTS.match(p.hostname or ""):
            raise ArchiveError(f"download redirected to a host that is not allowed: {p.hostname}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url: str, max_bytes: int = MAX_BYTES, opener=None) -> bytes:
    source_kind(url)
    opener = opener or urllib.request.build_opener(_Redirects)
    req = urllib.request.Request(direct_url(url), headers={"User-Agent": "eco-lean-bench-leaderboard"})
    try:
        with opener.open(req, timeout=120) as r:
            n = r.headers.get("Content-Length")
            if n and n.isdigit() and int(n) > max_bytes:
                raise ArchiveError(f"archive is larger than {max_bytes // (1024 * 1024)} MB")
            body = r.read(max_bytes + 1)
    except urllib.error.HTTPError as e:
        raise ArchiveError(f"download failed: HTTP {e.code}") from None
    except urllib.error.URLError as e:
        raise ArchiveError(f"download failed: {e.reason}") from None
    if len(body) > max_bytes:
        raise ArchiveError(f"archive is larger than {max_bytes // (1024 * 1024)} MB")
    return body


def _check_name(name: str) -> str:
    """Validate one member path; return its folder ('' for top level)."""
    if not name or name.startswith(("/", "\\")) or "\\" in name or re.match(r"^[A-Za-z]:", name):
        raise ArchiveError(f"{name!r}: absolute or non-portable path")
    parts = name.rstrip("/").split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise ArchiveError(f"{name!r}: path with '..', '.' or an empty part")
    if len(parts) > 2:
        raise ArchiveError(f"{name!r}: files must sit at the top level or inside one folder")
    return parts[0] if len(parts) == 2 else ""


def read_archive(data: bytes) -> tuple[dict[str, str], list[str]]:
    """L6. Returns ({file name: text}, notes). Raises ArchiveError on any violation."""
    if len(data) > MAX_BYTES:
        raise ArchiveError("archive is larger than 25 MB")
    members: list[tuple[str, str, object]] = []   # (name, kind, handle)
    if data[:4] == b"PK\x03\x04" or data[:4] == b"PK\x05\x06":
        try:
            zf = zipfile.ZipFile(io.BytesIO(data))
            infos = zf.infolist()
        except zipfile.BadZipFile:
            raise ArchiveError("not a readable zip file") from None
        if len(infos) > MAX_MEMBERS:
            raise ArchiveError(f"archive has more than {MAX_MEMBERS} members")
        for i in infos:
            mode = (i.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise ArchiveError(f"{i.filename!r}: symlinks are not allowed")
            if mode not in (0, 0o100000, 0o040000):
                raise ArchiveError(f"{i.filename!r}: special files are not allowed")
            members.append((i.filename, "dir" if i.is_dir() else "file", (zf, i)))
    elif data[:2] == b"\x1f\x8b":
        try:
            tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
            while True:
                m = tf.next()
                if m is None:
                    break
                if len(members) >= MAX_MEMBERS:
                    raise ArchiveError(f"archive has more than {MAX_MEMBERS} members")
                if m.issym() or m.islnk():
                    raise ArchiveError(f"{m.name!r}: symlinks and hard links are not allowed")
                if not (m.isfile() or m.isdir()):
                    raise ArchiveError(f"{m.name!r}: special files are not allowed")
                members.append((m.name + ("/" if m.isdir() else ""), "dir" if m.isdir() else "file", (tf, m)))
        except (tarfile.TarError, EOFError, OSError) as e:
            raise ArchiveError(f"not a readable tar.gz file ({e.__class__.__name__})") from None
    else:
        raise ArchiveError("the archive must be a .zip or a .tar.gz")

    files: dict[str, str] = {}
    notes: list[str] = []
    folders: set[str] = set()
    top_level = False
    total = 0
    for name, kind, (arc, info) in members:
        if name in ("./",):
            continue
        name = name[2:] if name.startswith("./") else name
        folder = _check_name(name)
        if kind == "dir":
            if folder:
                raise ArchiveError(f"{name!r}: files must sit at the top level or inside one folder")
            folders.add(name.rstrip("/"))
            continue
        base = name.rsplit("/", 1)[-1]
        if base in IGNORED:
            notes.append(f"{name}: ignored (only the workflow's own kernel run is listed)")
            continue
        if folder:
            folders.add(folder)
        else:
            top_level = True
        if not NAME_RE.match(base):
            raise ArchiveError(f"{name!r}: every file must be named ELB-<task id>.lean")
        if base in files:
            raise ArchiveError(f"{name!r}: the same task file appears twice")
        size = info.file_size if isinstance(arc, zipfile.ZipFile) else info.size
        if size > MAX_FILE_BYTES:
            raise ArchiveError(f"{name!r}: larger than {MAX_FILE_BYTES // (1024 * 1024)} MB")
        try:
            raw = arc.read(info) if isinstance(arc, zipfile.ZipFile) else arc.extractfile(info).read(MAX_FILE_BYTES + 1)
        except (zipfile.BadZipFile, zlib.error, tarfile.TarError, EOFError, OSError, RuntimeError):
            raise ArchiveError(f"{name!r}: could not be unpacked") from None
        if len(raw) > MAX_FILE_BYTES:
            raise ArchiveError(f"{name!r}: larger than {MAX_FILE_BYTES // (1024 * 1024)} MB")
        total += len(raw)
        if total > MAX_TOTAL_BYTES:
            raise ArchiveError("archive unpacks to more than 60 MB")
        try:
            files[base] = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise ArchiveError(f"{name!r}: not UTF-8 text") from None
    if len(folders) > 1 or (folders and top_level):
        raise ArchiveError("files must sit at the top level or inside one folder, not both or several")
    if not files:
        raise ArchiveError("the archive holds no ELB-*.lean files")
    return files, notes


def fetch_all(sub: dict, out: Path, fetch=download) -> dict:
    """Download, check and unpack every archive named in submission.json."""
    report: dict = {"archives": {}, "errors": []}
    for cfg, url in sorted((sub.get("archives") or {}).items()):
        entry = {"url": url}
        try:
            entry["source"] = source_kind(url)
            data = fetch(url)
            entry["sha256"] = sha256(data)
            entry["bytes"] = len(data)
            files, notes = read_archive(data)
            entry["files"] = sorted(files)
            entry["notes"] = notes
            for name, text in files.items():
                p = Path(out) / cfg / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8")
        except ArchiveError as e:
            report["errors"].append(f"{cfg} archive: {e}")
        report["archives"][cfg] = entry
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--submission", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True, help="folder for the unpacked files")
    ap.add_argument("--report", type=Path, default=Path("archive.json"))
    a = ap.parse_args(argv)
    sub = read_json(a.submission)
    report = fetch_all(sub, a.out) if not sub.get("errors") else {"archives": {}, "errors": []}
    write_json(a.report, report)
    print("archives ok" if not report["errors"] else "\n".join(report["errors"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
