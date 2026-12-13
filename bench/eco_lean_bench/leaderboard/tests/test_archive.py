"""L6: archive rules and allowed sources."""
from __future__ import annotations

import io
import tarfile
import unittest
import zipfile

from _helpers import SOLVED

import fetch_archive as fa


def make_zip(members: dict[str, bytes], symlink: str | None = None) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in members.items():
            z.writestr(name, data)
        if symlink:
            info = zipfile.ZipInfo(symlink)
            info.external_attr = (0o120777 << 16)
            z.writestr(info, "/etc/passwd")
    return buf.getvalue()


def make_tgz(members: dict[str, bytes], symlink: str | None = None, hardlink: str | None = None) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
        for name, kind in ((symlink, tarfile.SYMTYPE), (hardlink, tarfile.LNKTYPE)):
            if name:
                info = tarfile.TarInfo(name)
                info.type = kind
                info.linkname = "ELB-123.lean"
                t.addfile(info)
    return buf.getvalue()


GOOD = {"ELB-123.lean": SOLVED.encode(), "ELB-E-P1-Bridge.lean": b"import Mathlib\n"}


class Archive(unittest.TestCase):
    def test_zip_and_tgz_ok_top_level_or_one_folder(self):
        for data in (make_zip(GOOD), make_tgz(GOOD), make_zip({f"run/{k}": v for k, v in GOOD.items()}),
                     make_tgz({f"run/{k}": v for k, v in GOOD.items()})):
            files, _ = fa.read_archive(data)
            self.assertEqual(sorted(files), sorted(GOOD))

    def test_zip_slip(self):
        for name in ("../ELB-123.lean", "run/../../ELB-123.lean", "a/b/ELB-123.lean"):
            with self.subTest(name=name):
                with self.assertRaises(fa.ArchiveError):
                    fa.read_archive(make_zip({name: b"x"}))
                with self.assertRaises(fa.ArchiveError):
                    fa.read_archive(make_tgz({name: b"x"}))

    def test_absolute_path(self):
        for name in ("/tmp/ELB-123.lean", "C:/ELB-123.lean", "\\ELB-123.lean"):
            with self.subTest(name=name):
                with self.assertRaises(fa.ArchiveError):
                    fa.read_archive(make_zip({name: b"x"}))
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_tgz({"/tmp/ELB-123.lean": b"x"}))

    def test_symlinks_and_hardlinks(self):
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_zip(GOOD, symlink="ELB-124.lean"))
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_tgz(GOOD, symlink="ELB-124.lean"))
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_tgz(GOOD, hardlink="ELB-124.lean"))

    def test_oversize(self):
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(b"PK\x03\x04" + b"\0" * (fa.MAX_BYTES + 1))
        big = make_zip({"ELB-123.lean": b"a" * (fa.MAX_FILE_BYTES + 1)})       # small compressed, big inside
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(big)

    def test_too_many_members(self):
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_zip({f"ELB-{i}.lean": b"x" for i in range(fa.MAX_MEMBERS + 1)}))

    def test_wrong_names(self):
        for name in ("solution.lean", "ELB-123.txt", "ELB-123.lean.zip", ".DS_Store", "__MACOSX/ELB-123.lean",
                     "elb-123.lean"):
            with self.subTest(name=name):
                with self.assertRaises(fa.ArchiveError):
                    fa.read_archive(make_zip({**GOOD, name: b"x"}))

    def test_two_folders_or_mixed(self):
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_zip({"a/ELB-123.lean": b"x", "b/ELB-124.lean": b"x"}))
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_zip({"ELB-123.lean": b"x", "b/ELB-124.lean": b"x"}))

    def test_not_an_archive(self):
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(b"just some text")
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(b"PK\x03\x04garbage")

    def test_result_json_is_ignored(self):
        files, notes = fa.read_archive(make_zip({**GOOD, "result.json": b'{"solved": 999}'}))
        self.assertNotIn("result.json", files)
        self.assertTrue(any("ignored" in n for n in notes))

    def test_not_utf8(self):
        with self.assertRaises(fa.ArchiveError):
            fa.read_archive(make_zip({"ELB-123.lean": b"\xff\xfe\x00"}))


class Sources(unittest.TestCase):
    SHA = "0123456789abcdef0123456789abcdef01234567"

    def test_allowed(self):
        for url in ("https://github.com/user-attachments/files/123456/run.zip",
                    f"https://github.com/someone/proofs/blob/{self.SHA}/runs/run.tar.gz",
                    f"https://github.com/someone/proofs/raw/{self.SHA}/run.zip",
                    f"https://github.com/someone/proofs/archive/{self.SHA}.zip",
                    f"https://huggingface.co/datasets/someone/proofs/resolve/{self.SHA}/run.zip",
                    f"https://huggingface.co/someone/model/blob/{self.SHA}/run.tar.gz"):
            with self.subTest(url=url):
                fa.source_kind(url)

    def test_wrong_host_or_unpinned(self):
        for url in ("https://example.com/run.zip",
                    "http://github.com/user-attachments/files/1/run.zip",
                    "https://github.com/someone/proofs/blob/main/run.zip",
                    "https://github.com/someone/proofs/archive/refs/heads/main.zip",
                    f"https://huggingface.co/datasets/someone/proofs/resolve/main/run.zip",
                    "https://raw.githubusercontent.com/someone/proofs/main/run.zip",
                    "https://github.com.evil.example/user-attachments/files/1/run.zip",
                    "https://user:pw@github.com/user-attachments/files/1/run.zip",
                    f"https://github.com/someone/proofs/raw/{self.SHA}/../../x.zip",
                    "https://drive.google.com/file/d/abc/view"):
            with self.subTest(url=url):
                with self.assertRaises(fa.ArchiveError):
                    fa.source_kind(url)

    def test_redirect_to_other_host_is_refused(self):
        h = fa._Redirects()
        with self.assertRaises(fa.ArchiveError):
            h.redirect_request(None, None, 302, "Found", {}, "https://evil.example/x.zip")
        with self.assertRaises(fa.ArchiveError):
            h.redirect_request(None, None, 302, "Found", {}, "http://objects.githubusercontent.com/x")

    def test_fetch_all_records_hash_and_rejects_bad_source(self):
        import tempfile
        from pathlib import Path
        out = Path(tempfile.mkdtemp())
        data = make_zip(GOOD)
        rep = fa.fetch_all({"archives": {"frozen": "https://github.com/user-attachments/files/1/run.zip",
                                         "extracted": "https://example.com/run.zip"}}, out, fetch=lambda u: data)
        self.assertEqual(rep["archives"]["frozen"]["sha256"], fa.sha256(data))
        self.assertTrue((out / "frozen" / "ELB-123.lean").exists())
        self.assertEqual(len(rep["errors"]), 1)
        self.assertIn("allowed source", rep["errors"][0])


if __name__ == "__main__":
    unittest.main()
