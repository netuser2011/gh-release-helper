# -*- coding: utf-8 -*-
"""SHA-256 校验纯逻辑测试：解析校验文件、正文查找、自动溯源、文件核验。全程离线。"""

import hashlib
import tempfile
import unittest
from pathlib import Path

import checksum as cs


class ParseChecksumTextTest(unittest.TestCase):
    def test_gnu_two_spaces_and_binary_star(self):
        h = "a" * 64
        text = f"{h}  app-win.zip\n{h} *app-win.exe\n# comment\n"
        self.assertEqual(cs.parse_checksum_text(text),
                         {"app-win.zip": h, "app-win.exe": h})

    def test_bsd_format(self):
        h = "b" * 64
        text = f"SHA256 (setup.exe) = {h}\n"
        self.assertEqual(cs.parse_checksum_text(text), {"setup.exe": h})

    def test_name_first_format(self):
        h = "c" * 64
        self.assertEqual(cs.parse_checksum_text(f"app.zip {h}"), {"app.zip": h})

    def test_ignores_garbage(self):
        self.assertEqual(cs.parse_checksum_text("not a checksum\n  \n# hi\n"), {})


class FindChecksumTest(unittest.TestCase):
    def setUp(self):
        self.h = "d" * 64
        self.release = {
            "body": f"# Release\n`app.zip` SHA256: {self.h}",
            "assets": [
                {"name": "app.zip", "browser_download_url": "https://x/app.zip"},
                {"name": "SHA256SUMS", "browser_download_url": "https://x/SHA256SUMS"},
            ],
        }

    def test_find_in_body(self):
        self.assertEqual(cs.find_in_body(self.release["body"], "app.zip"), self.h)
        self.assertEqual(cs.find_in_body(self.release["body"], "other.zip"), "")

    def test_find_checksum_from_body(self):
        self.assertEqual(cs.find_checksum(self.release, "app.zip"), self.h)

    def test_find_checksum_from_checksum_asset(self):
        self.release["body"] = ""
        self.assertEqual(
            cs.find_checksum(self.release, "app.zip", lambda url: f"{self.h}  app.zip"),
            self.h,
        )

    def test_checksum_asset_fetch_failure_falls_back_empty(self):
        self.release["body"] = ""
        def boom(url):
            raise OSError("network down")
        self.assertEqual(cs.find_checksum(self.release, "app.zip", boom), "")

    def test_checksum_assets_prioritizes_sha256(self):
        names = [a["name"] for a in cs.checksum_assets(self.release)]
        self.assertEqual(names, ["SHA256SUMS"])


class VerifyFileTest(unittest.TestCase):
    def test_looks_like_sha256(self):
        self.assertTrue(cs.looks_like_sha256("A" * 64))
        self.assertFalse(cs.looks_like_sha256("abc"))
        self.assertFalse(cs.looks_like_sha256("z" * 64))

    def test_verify_matches_and_mismatch(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "app.zip"
            p.write_bytes(b"hello world")
            digest = hashlib.sha256(b"hello world").hexdigest()
            self.assertTrue(cs.verify_file(p, digest.upper()))
            self.assertFalse(cs.verify_file(p, "0" * 64))
            self.assertFalse(cs.verify_file(p, "not-a-hash"))
            self.assertEqual(cs.sha256_of(p), digest)


if __name__ == "__main__":
    unittest.main()
