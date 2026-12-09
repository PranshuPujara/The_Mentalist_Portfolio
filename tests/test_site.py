"""Automated tests for profile validation, deterministic builds, isolation, and JS syntax."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import build  # noqa: E402
import content  # noqa: E402
import metrics  # noqa: E402
import validate  # noqa: E402


class TestProfileValidation(unittest.TestCase):
    def test_main_profile_passes_strict(self):
        p = content.load(os.path.join(ROOT, "profile.json"))
        errors, _ = validate.validate(p, ROOT, strict=True)
        self.assertEqual(errors, [], f"profile.json failed strict validation: {errors}")

    def test_example_profile_passes_non_strict(self):
        ex_dir = os.path.join(ROOT, "examples", "sheldon")
        p = content.load(os.path.join(ex_dir, "profile.json"))
        errors, _ = validate.validate(p, ex_dir, strict=False)
        self.assertEqual(errors, [], f"sheldon profile failed validation: {errors}")

    def test_strict_rejects_placeholder(self):
        p = content.load(os.path.join(ROOT, "profile.json"))
        bad = json.loads(json.dumps(p))
        bad["person"]["github"] = "YOUR_GITHUB_USERNAME"
        errors, _ = validate.validate(bad, ROOT, strict=True)
        self.assertTrue(any("YOUR_GITHUB_USERNAME" in e or "placeholder" in e.lower() for e in errors))

    def test_rejects_oversized_first_name(self):
        p = content.load(os.path.join(ROOT, "profile.json"))
        bad = json.loads(json.dumps(p))
        bad["person"]["first"] = "WWWWWWWWWWWWWW"
        errors, _ = validate.validate(bad, ROOT, strict=False)
        self.assertTrue(any("person.first" in e for e in errors))


class TestBuildDeterminismAndOutput(unittest.TestCase):
    def test_deterministic_build(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            for d in (d1, d2):
                res = subprocess.run(
                    [sys.executable, os.path.join(ROOT, "build.py"), "--strict", "--out", d],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            for fname in ("index.html", "stats.json"):
                with open(os.path.join(d1, fname), "rb") as f1, open(os.path.join(d2, fname), "rb") as f2:
                    self.assertEqual(f1.read(), f2.read(), f"{fname} is not deterministic across builds")

    def test_no_unreplaced_markers_and_required_dom(self):
        with tempfile.TemporaryDirectory() as out:
            res = subprocess.run(
                [sys.executable, os.path.join(ROOT, "build.py"), "--strict", "--out", out],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
                html = f.read()
            with open(os.path.join(out, "stats.json"), encoding="utf-8") as f:
                stats = json.load(f)

        self.assertIsNone(re.search(r"\{\{\s*[A-Z0-9_]+\s*\}\}", html), "Unreplaced template marker found in HTML")
        for dom_id in ("tour", "stage", "vp", "world", "board", "subj-paper", "tc", "walk", "skip", "pause", "cfg", "stats-seed"):
            self.assertIn(f'id="{dom_id}"', html, f"Missing required element #{dom_id}")
        self.assertEqual(stats.get("schema"), 1)
        self.assertIn("codeforces", stats)
        self.assertIn("leetcode", stats)

    def test_example_contains_no_author_text(self):
        ex_profile = os.path.join(ROOT, "examples", "sheldon", "profile.json")
        with tempfile.TemporaryDirectory() as out:
            res = subprocess.run(
                [sys.executable, os.path.join(ROOT, "build.py"), "--profile", ex_profile, "--out", out],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, f"example build failed: {res.stderr}")
            with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
                html = f.read().lower()
        for token in ("pranshu", "pujara", "nirma"):
            self.assertNotIn(token, html, f"Author token '{token}' leaked into example build")


class TestGeneratedJavaScript(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js not installed")
    def test_inline_scripts_pass_node_syntax_check(self):
        with tempfile.TemporaryDirectory() as out:
            res = subprocess.run(
                [sys.executable, os.path.join(ROOT, "build.py"), "--strict", "--out", out],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
                html = f.read()

        blocks = re.findall(r"<script([^>]*)>(.*?)</script>", html, re.S)
        js_blocks = [body for attrs, body in blocks if "application/json" not in attrs]
        self.assertGreaterEqual(len(js_blocks), 3)

        for idx, code in enumerate(js_blocks):
            with tempfile.NamedTemporaryFile(suffix=".js", mode="w", encoding="utf-8", delete=False) as tf:
                tf.write(code)
                path = tf.name
            try:
                res = subprocess.run(["node", "--check", path], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, f"Script block {idx} failed syntax check:\n{res.stderr}")
            finally:
                os.remove(path)


class TestMetrics(unittest.TestCase):
    def test_fit_bounds(self):
        fitted = metrics.fit("A VERY LONG HEADLINE STRING", "serif", 48, 200)
        self.assertGreaterEqual(fitted, 6.0)
        self.assertLessEqual(fitted, 48.0)


if __name__ == "__main__":
    unittest.main()
