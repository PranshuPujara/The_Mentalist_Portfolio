"""Automated tests for profile validation, deterministic builds, isolation, JS syntax, page structure and link previews.

Run them all with:  python3 -m unittest discover -s tests -v
"""
import base64
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from html.parser import HTMLParser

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

    def test_links_that_leave_the_page_open_in_a_new_tab(self):
        """A visitor who follows a case, a profile or a live demo must still have the portfolio waiting. Web addresses and the resume open in a new tab (noopener,
        and said aloud to screen readers); in-page links and mailto: stay where they are."""
        with tempfile.TemporaryDirectory() as out:
            res = subprocess.run([sys.executable, os.path.join(ROOT, "build.py"), "--out", out], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
                html = f.read()
        body = re.sub(r"<script\b.*?</script>", "", html[html.index("<body"):], flags=re.S)
        anchors = re.findall(r"<a\b([^>]*)>(.*?)</a>", body, re.S)
        self.assertTrue(anchors)
        outbound = 0
        for attrs, inner in anchors:
            href = re.search(r'href="([^"]*)"', attrs).group(1)
            if href.startswith(("#", "mailto:", "tel:")):
                self.assertNotIn("target=", attrs, f"{href} should stay in this tab")
                continue
            outbound += 1
            self.assertIn('target="_blank"', attrs, f"{href} should open in a new tab")
            self.assertIn("noopener", attrs, f"{href} needs rel=noopener")
            self.assertTrue("opens in a new tab" in attrs or "opens in a new tab" in inner, f"{href} should say it opens in a new tab")
        self.assertGreater(outbound, 5)

    def test_tour_recording_ships_next_to_the_page_and_stays_small(self):
        """The tour's sound bed is a recording served beside index.html and fetched only when sound is turned on: it must be built into the output, be an MP3, be
        small, and be named in the page's config."""
        with tempfile.TemporaryDirectory() as out:
            res = build_to(out)
            self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            html = read_page(out)
            path = os.path.join(out, "rain-thunder.mp3")
            self.assertTrue(os.path.exists(path), "rain-thunder.mp3 was not written next to index.html")
            with open(path, "rb") as f:
                raw = f.read()
        self.assertIn('"ambienceUrl": "rain-thunder.mp3"', html)
        self.assertTrue(raw[:3] == b"ID3" or (raw[0] == 0xFF and raw[1] & 0xE0 == 0xE0), "the recording does not look like an MP3")
        self.assertLess(len(raw), 720 * 1024, "the recording is too big to download when sound is turned on")

    def test_case_000_opens_with_tiger_tiger_and_a_print(self):
        """The Case 000 sheet starts with the line 'tiger tiger!' (before the title) and carries the generated fingerprint."""
        with tempfile.TemporaryDirectory() as out:
            res = build_to(out)
            self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            html = read_page(out)
        sheet = html[html.index('class="c0-sheet'):]
        self.assertLess(sheet.index("tiger tiger!"), sheet.index('id="c0t"'))
        self.assertIn('id="c0print"', sheet)
        self.assertIn('id="c0rings"', sheet)

    def test_rooms_do_not_cover_the_red_thread_in_the_dark_theme(self):
        """The thread sits above each room's wash. If the z-index reset loses to style.css, every room stacks above the rail and hides it."""
        with open(os.path.join(ROOT, "src", "rooms.css"), encoding="utf-8") as f:
            css = f.read()
        self.assertIn(".page>.sec:not(#rail),.page>.cold:not(#rail){z-index:auto}", css)

    def test_every_card_on_the_board_leads_somewhere_that_exists(self):
        """Each pinned card's data-go must be an id on the page, and each ledger row is addressable (ev-1, ev-2, ...) so a slip can lead to the row it is about."""
        with tempfile.TemporaryDirectory() as out:
            res = build_to(out)
            self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            html = read_page(out)
        goes = re.findall(r'class="bcard" data-go="#([^"]+)"', html)
        self.assertEqual(len(goes), 7, "three cases and four evidence slips")
        for g in goes:
            self.assertIn(f'id="{g}"', html, f"a card on the board leads to #{g}, which is not on the page")
        rows = re.findall(r'<li id="(ev-\d+)" class="ev', html)
        self.assertGreaterEqual(len(rows), 4)

    def test_case_000_can_be_found(self):
        """Case 000 is opened by a small red face at the very end of the thread, so the way to it is laid out: the sealed card says the key is small and red, pressing it
        says where, and the footer has a note for the face (shown only once the footer has been in view)."""
        with tempfile.TemporaryDirectory() as out:
            res = build_to(out)
            self.assertEqual(res.returncode, 0, f"build.py failed: {res.stderr}")
            html = read_page(out)
        self.assertIn("The key is small and red.", html)
        self.assertIn('class="door-note', html)
        self.assertIn("The key is small and red. Look closer.", html)
        self.assertIn("the very bottom of the file", html)
        self.assertIn('id="door"', html)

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
                html = f.read().lower().replace("https://github.com/pranshupujara/the_mentalist_portfolio", "")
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


# ---------------------------------------------------------------------------------------------------------------------
# The classes below look at the built page itself. They build without --strict, so they also pass on a fork whose
# profile.json still has placeholders; the strict tests above are the ones that insist it is finished.
# ---------------------------------------------------------------------------------------------------------------------

PAGE_BUDGET = 1024 * 1024        # the whole page is one file; 900 KB is the target, this is the limit
OG_MAX_BYTES = 300 * 1024        # WhatsApp skips preview pictures above about 300 KB
SHOW_NAMES = re.compile(r"mentalist|patrick jane|teresa lisbon|red john", re.I)


def build_to(out, profile=None, env=None):
    """Build into `out`; SITE_URL is removed from the environment unless the test sets it."""
    cmd = [sys.executable, os.path.join(ROOT, "build.py"), "--out", out]
    if profile:
        cmd += ["--profile", profile]
    e = {k: v for k, v in os.environ.items() if k != "SITE_URL"}
    e.update(env or {})
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=e)


def build_without_site_url(out, env=None):
    """Build the real profile with site.url cleared, so the 'no address' branch is exercised regardless of whether profile.json sets a custom domain."""
    with open(os.path.join(ROOT, "profile.json"), encoding="utf-8") as f:
        p = json.load(f)
    p.setdefault("site", {})["url"] = ""
    fd, path = tempfile.mkstemp(prefix=".tmp-nosite-", suffix=".json", dir=ROOT)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(p, f)
        return build_to(out, profile=path, env=env)
    finally:
        os.remove(path)


def read_page(out):
    with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
        return f.read()


class PageScan(HTMLParser):
    """Collects what the structural tests need from the page."""

    def __init__(self):
        super().__init__()
        self.ids, self.imgs_without_alt, self.unsafe_blank, self.external = [], [], [], []
        self.lang = self.description = self.viewport = False
        self.title, self._in_title = "", False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html" and a.get("lang"):
            self.lang = True
        if tag == "title":
            self._in_title = True
        if tag == "meta" and a.get("name") == "description" and a.get("content"):
            self.description = True
        if tag == "meta" and a.get("name") == "viewport":
            self.viewport = True
        if tag == "img" and "alt" not in a:
            self.imgs_without_alt.append(str(a.get("src", ""))[:40])
        if tag == "a" and a.get("target") == "_blank" and "noopener" not in (a.get("rel") or ""):
            self.unsafe_blank.append(str(a.get("href", ""))[:60])
        remote = ("http://", "https://", "//")
        if tag in ("script", "img", "source", "iframe") and str(a.get("src", "")).startswith(remote):
            self.external.append(a["src"][:70])
        if tag == "link" and str(a.get("href", "")).startswith(remote) and a.get("rel") != "canonical":
            self.external.append(a["href"][:70])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def jpeg_size(path):
    with open(path, "rb") as f:
        d = f.read()
    i = 2
    while i < len(d):
        if d[i] != 0xFF:
            i += 1
            continue
        if d[i + 1] in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", d[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    return 0, 0


class TestPageStructure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._dir = tempfile.mkdtemp(prefix="site-test-")
        res = build_to(cls._dir)
        if res.returncode != 0:
            raise AssertionError(f"build.py failed: {res.stdout}{res.stderr}")
        cls.html = read_page(cls._dir)
        cls.scan = PageScan()
        cls.scan.feed(cls.html)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._dir, ignore_errors=True)

    def test_every_id_is_unique(self):
        # The film, the case file and the generated SVGs are one document and $('#id') returns the first match,
        # so a repeated id can silently wire a handler to the wrong element.
        dup = sorted({i for i in self.scan.ids if self.scan.ids.count(i) > 1})
        self.assertEqual(dup, [], f"ids used more than once: {dup}")

    def test_the_two_walk_buttons_have_their_own_ids(self):
        self.assertEqual(self.html.count('id="walk"'), 1, "the film's Walk in button is #walk, once")
        self.assertEqual(self.html.count('id="palace-walk"'), 1, "the memory palace's button is #palace-walk, once")

    def test_images_have_alt_text(self):
        self.assertEqual(self.scan.imgs_without_alt, [])

    def test_new_tab_links_are_noopener(self):
        self.assertEqual(self.scan.unsafe_blank, [])

    def test_nothing_is_loaded_from_another_site(self):
        external = [u for u in self.scan.external if not u.startswith("https://www.clarity.ms/tag/")]
        self.assertEqual(external, [])
        self.assertIsNone(re.search(r"url\(\s*['\"]?(?:https?:)?//|@import", self.html), "a stylesheet reaches another site")

    def test_document_basics(self):
        self.assertTrue(self.scan.lang, "<html> needs a lang attribute")
        self.assertTrue(self.scan.title.strip(), "the page needs a <title>")
        self.assertTrue(self.scan.description, "the page needs a meta description")
        self.assertTrue(self.scan.viewport, "the page needs a viewport meta tag")

    def test_page_weight(self):
        size = len(self.html.encode("utf-8"))
        self.assertLess(size, PAGE_BUDGET, f"the page is {size // 1024} KB; the limit is {PAGE_BUDGET // 1024} KB")


class TestExampleFork(unittest.TestCase):
    def test_example_has_its_own_name_and_no_show_specific_names(self):
        with tempfile.TemporaryDirectory() as out:
            res = build_to(out, profile=os.path.join(ROOT, "examples", "sheldon", "profile.json"))
            self.assertEqual(res.returncode, 0, f"example build failed: {res.stdout}{res.stderr}")
            html = read_page(out)
        self.assertIn("Sheldon", html)
        # allowed: the third chapter mark of the walk (`CHAPTERS` in src/tour.js; a fork renames it there) and the footer's repo link
        cleaned = html.replace("https://github.com/PranshuPujara/The_Mentalist_Portfolio", "").replace("['Patrick Jane', .37]", "")
        self.assertEqual(SHOW_NAMES.findall(cleaned), [], "the example page carries the original show's names")


class TestLinkPreview(unittest.TestCase):
    def test_preview_picture_has_the_right_shape_and_weight(self):
        path = os.path.join(ROOT, "images", "og.jpg")
        self.assertTrue(os.path.isfile(path), "images/og.jpg is missing: run python3 scripts/og.py")
        self.assertEqual(jpeg_size(path), (1200, 630))
        self.assertLessEqual(os.path.getsize(path), OG_MAX_BYTES)

    def test_without_a_site_address_there_is_no_preview_picture_tag(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(build_without_site_url(out).returncode, 0)
            html = read_page(out)
            self.assertNotIn("og:image", html)
            self.assertIn('name="twitter:card" content="summary"', html)
            self.assertFalse(os.path.exists(os.path.join(out, "og.jpg")))

    def test_site_url_from_the_deploy_gives_the_full_preview(self):
        with tempfile.TemporaryDirectory() as out:
            res = build_without_site_url(out, env={"SITE_URL": "https://example.github.io/folio"})
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            html = read_page(out)
            self.assertIn('rel="canonical" href="https://example.github.io/folio/"', html)
            self.assertIn('property="og:image" content="https://example.github.io/folio/og.jpg"', html)
            self.assertIn("summary_large_image", html)
            self.assertTrue(os.path.isfile(os.path.join(out, "og.jpg")), "the picture must be published next to index.html")

    def test_site_url_is_validated(self):
        p = content.load(os.path.join(ROOT, "profile.json"))
        bad = json.loads(json.dumps(p))
        bad["site"]["url"] = "not a url"
        errors, _ = validate.validate(bad, ROOT, strict=False)
        self.assertTrue(any("site.url" in e for e in errors), errors)
        good = json.loads(json.dumps(p))
        good["site"]["url"] = "https://example.github.io/folio/"
        errors, _ = validate.validate(good, ROOT, strict=False)
        self.assertFalse(any("site.url" in e for e in errors), errors)

    def test_site_url_is_documented(self):
        with open(os.path.join(ROOT, "docs", "profile-reference.md"), encoding="utf-8") as f:
            self.assertIn("| `url` |", f.read())
        with open(os.path.join(ROOT, "docs", "deploy.md"), encoding="utf-8") as f:
            self.assertIn("site.url", f.read())


class _FakePlatforms(BaseHTTPRequestHandler):
    """Stands in for Codeforces and LeetCode. Class attribute `history_ok` switches the LeetCode history call on and off."""
    history_ok = True

    def log_message(self, *args):
        pass

    def _send(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if "user.info" in self.path:
            self._send({"status": "OK", "result": [{"rating": 1190, "maxRating": 1204, "rank": "newbie", "maxRank": "pupil"}]})
        else:
            self._send({"status": "OK", "result": [{"contestName": "R1", "oldRating": 1200, "newRating": 1190, "ratingUpdateTimeSeconds": 1700000000}]})

    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["query"]
        if "userContestRankingInfo" in q:
            self._send({"data": {"userContestRanking": {"attendedContestsCount": 9, "rating": 1650.4, "globalRanking": 5, "totalParticipants": 9, "topPercentage": 13.4}}})
        elif "userContestHistory" in q:
            if self.history_ok:
                rows = [{"attended": True, "rating": 1500.2}, {"attended": False, "rating": 1999.0},
                        {"attended": True, "rating": 1707.3}, {"attended": True, "rating": 1650.4}]
                self._send({"data": {"userContestRankingHistory": rows}})
            else:
                self._send({"errors": [{"message": "unavailable"}]})
        else:
            self._send({"data": {"matchedUser": {"submitStatsGlobal": {"acSubmissionNum": [{"difficulty": "All", "count": 950}]}}}})


class TestFetchStatsPeak(unittest.TestCase):
    """The page shows the peak rating, so stats.json must carry the peak for both platforms."""

    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _FakePlatforms)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def fetch(self, out, history_ok=True):
        _FakePlatforms.history_ok = history_ok
        base = f"http://127.0.0.1:{self.port}"
        env = dict(os.environ, CF_API_BASE=base, LC_GRAPHQL=base + "/graphql", CF_HANDLE="a", LC_HANDLE="b", STATS_OUT=out)
        env.pop("PREVIOUS_STATS_URL", None)
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "fetch_stats.py")], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(out, encoding="utf-8") as f:
            return json.load(f)

    def test_peak_is_stored_for_both_platforms(self):
        with tempfile.TemporaryDirectory() as d:
            stats = self.fetch(os.path.join(d, "stats.json"))
        self.assertEqual((stats["codeforces"]["rating"], stats["codeforces"]["maxRating"]), (1190, 1204))
        self.assertEqual((stats["leetcode"]["rating"], stats["leetcode"]["maxRating"]), (1650, 1707))  # un-attended rows are ignored

    def test_peak_survives_a_failed_history_call_and_never_drops(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "stats.json")
            self.fetch(out)
            stats = self.fetch(out, history_ok=False)
            self.assertEqual(stats["leetcode"]["maxRating"], 1707)
            self.assertEqual(self.fetch(os.path.join(d, "fresh.json"), history_ok=False)["leetcode"]["maxRating"], 1650)  # no history yet: the current rating is the best known peak


if __name__ == "__main__":
    unittest.main()