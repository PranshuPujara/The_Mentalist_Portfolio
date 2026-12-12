"""Checks profile.json before anything is built, and says what to fix in plain words.

    errors    the build would fail or the page would be broken; the build stops.
    warnings  the page builds but something is probably not what you meant; the build goes on.

--strict (used by the deploy workflow) promotes leftover YOUR_* placeholders and leftover sample content to errors, so an
unfinished portfolio cannot be published by accident.
"""
import json
import os
import re

import content
import gen
import metrics as M

CASE_COUNT = 3
SAMPLE_EXHIBITS = ("forgesolve", "restaurant", "rescuel")
LEDGER_KINDS = ("leetcode", "codeforces", "codechef", "rank", "stat")
ROOM_ICONS = ("flask", "watch", "book", "reel", "gear", "tree", "nib", "square", "lens", "compass", "brain")
HANDLE = re.compile(r"^[\w.\-]{1,40}$")
IMG_OK = (".png", ".jpg", ".jpeg", ".webp", ".gif")
# Text that belongs to the sample portfolio this project was built from. Finding it in someone else's profile means a field was missed.
SAMPLE_TOKENS = ("Pranshu", "Pujara", "Nirma", "Ahmedabad", "ForgeSolve", "Rescuel", "Restaurant Intelligence", "GSSoC", "SmolLM2")
SUBTITLE_MAX = 60       # characters per subtitle line before it wraps on a phone
LINE_MAX = 640          # px: the width of the hero sheet's text column at 1440 wide


def _is_str(v):
    return isinstance(v, str) and v.strip() != ""


def validate(P, base_dir, strict=False):
    errors, warnings = [], []
    E, W = errors.append, warnings.append

    def need(path, v, kind, why=""):
        """Record an error unless v is the kind of thing wanted. Returns True when it is."""
        ok = {"str": _is_str(v), "list": isinstance(v, list), "dict": isinstance(v, dict),
              "int": isinstance(v, int) and not isinstance(v, bool), "num": isinstance(v, (int, float)) and not isinstance(v, bool)}[kind]
        if not ok:
            E(f"{path}: expected {'a number' if kind in ('int', 'num') else 'a ' + kind if kind != 'str' else 'some text'}{', ' + why if why else ''}.")
        return ok

    def sect(key):
        v = P.get(key)
        if v is None:
            E(f"{key}: this section is missing. Copy it from the sample profile.json.")
            return None
        return v

    def pair(path, v, what):
        if not (isinstance(v, list) and len(v) == 2 and all(_is_str(x) for x in v)):
            E(f"{path}: needs exactly two pieces of text ({what}).")
            return False
        return True

    # ---------------------------------------------------------------- person, handles, site
    person = sect("person")
    if person is not None and need("person", person, "dict"):
        for k in ("first", "last", "initials"):
            need(f"person.{k}", person.get(k), "str")
        if _is_str(person.get("initials")) and len(person["initials"]) > 3:
            E("person.initials: keep it to two or three letters, it sits inside a small round badge.")
        em = person.get("email", "")
        if em and not em.startswith("YOUR_") and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", em):
            W(f"person.email: '{em}' does not look like an email address.")
        for k in ("github", "linkedin", "x", "instagram"):
            v = person.get(k, "")
            if v and not v.startswith("YOUR_") and ("/" in v or " " in v):
                E(f"person.{k}: give only the username (like 'octocat'), not a full link.")
        r = person.get("resume", "")
        if r and not r.startswith("YOUR_") and not r.startswith(("http://", "https://")):
            E("person.resume: give a full link starting with https://, or leave it empty to hide the button.")
        for k in ("first", "last"):
            t = person.get(k)
            if _is_str(t) and M.width(t.upper(), "serif", 118, -.005) + 11.8 > LINE_MAX:
                E(f"person.{k}: '{t}' is too wide for the big headline. The two name lines must each fit one line (about 9 capital letters).")
    if person is not None and isinstance(P.get("cases"), list):
        gh = person.get("github", "")
        short = [c.get("title", f"cases[{i}]") for i, c in enumerate(P["cases"]) if isinstance(c, dict) and isinstance(c.get("repo"), str)
                 and not c["repo"].startswith(("http://", "https://"))]
        if not gh and short:
            E(f"person.github: needed to build the repository links for {', '.join(short)}. Add your username, or give each case's 'repo' as a full https link.")
    handles = sect("handles")
    if isinstance(handles, dict):
        for k, v in handles.items():
            if k not in ("codeforces", "leetcode", "codechef"):
                W(f"handles.{k}: only codeforces, leetcode and codechef are used.")
            elif v and not v.startswith("YOUR_") and not HANDLE.match(v):
                E(f"handles.{k}: '{v}' has characters a username cannot have. Use letters, digits, '.', '_' or '-'.")
    site = sect("site")
    if isinstance(site, dict):
        need("site.title", site.get("title"), "str")
        need("site.description", site.get("description"), "str")
        if _is_str(site.get("description")) and len(site["description"]) > 200:
            W("site.description: search results and link previews cut descriptions after about 160 characters.")
        u = site.get("url")
        if u in (None, ""):
            if not os.environ.get("SITE_URL"):   # the deploy workflow supplies it, so only a local build needs the reminder
                W("site.url: add the address the site will live at (https://...), so link previews can show a picture. See docs/deploy.md.")
        elif not _is_str(u) or not re.match(r"^https?://[^\s/]+\.[^\s/]+", u) or u.startswith("YOUR_"):
            E("site.url: use the full address, starting with https://, for example https://name.github.io/portfolio/")

    sy = P.get("sync", {})
    if not isinstance(sy, dict):
        E("sync: expected an object with directCodeforces, refreshMinutes and deductions.")
    else:
        for k in ("directCodeforces", "deductions"):
            if k in sy and not isinstance(sy[k], bool):
                E(f"sync.{k}: must be true or false.")
        if "refreshMinutes" in sy and not (isinstance(sy["refreshMinutes"], int) and not isinstance(sy["refreshMinutes"], bool) and 1 <= sy["refreshMinutes"] <= 1440):
            E("sync.refreshMinutes: a whole number of minutes between 1 and 1440.")

    # ---------------------------------------------------------------- hero
    hero = sect("hero")
    if isinstance(hero, dict):
        for k, what in (("typed", "the two typed lines at the top of the sheet"), ("role", "the two redacted role lines"),
                        ("quote", "the two lines of the quote"), ("stamp", "the two words of the red stamp")):
            pair(f"hero.{k}", hero.get(k), what)
        need("hero.tape", hero.get("tape"), "str")
        if isinstance(hero.get("role"), list):
            for i, t in enumerate(hero["role"]):
                if _is_str(t) and M.width(t, "type", 17) + 1.7 > LINE_MAX:
                    E(f"hero.role[{i}]: '{t[:40]}...' is too long for one line. Keep each role line under about 68 characters.")
        if isinstance(hero.get("stamp"), list):
            for i, t in enumerate(hero["stamp"]):
                if _is_str(t) and len(t) > 14:
                    W(f"hero.stamp[{i}]: '{t}' may not fit inside the stamp. Keep each word under 14 characters.")

    # ---------------------------------------------------------------- subject
    subj = sect("subject")
    if isinstance(subj, dict):
        for k in ("lede", "filedBy", "words", "wordsCredit"):
            need(f"subject.{k}", subj.get(k), "str")
        fl = subj.get("fields")
        if need("subject.fields", fl, "list"):
            if not 4 <= len(fl) <= 8:
                W("subject.fields: between 4 and 8 rows reads best.")
            for i, f in enumerate(fl):
                if not (isinstance(f, dict) and _is_str(f.get("label")) and _is_str(f.get("value"))):
                    E(f"subject.fields[{i}]: each row needs a 'label' and a 'value'.")
                elif f.get("circle") and f["circle"] not in f["value"]:
                    E(f"subject.fields[{i}].circle: '{f['circle']}' must appear inside the value '{f['value']}'.")
        if _is_str(subj.get("words")) and "==" not in subj["words"]:
            W("subject.words: wrap a phrase in == == to highlight it, as in '==what others miss=='.")

    # ---------------------------------------------------------------- cases
    cases = sect("cases")
    used = set()
    if need("cases", cases, "list"):
        if len(cases) != CASE_COUNT:
            E(f"cases: the page, the film and the whiteboard are composed for exactly {CASE_COUNT} cases; you have {len(cases)}.")
        for i, c in enumerate(cases):
            p = f"cases[{i}]"
            if not isinstance(c, dict):
                E(f"{p}: expected an object.")
                continue
            for k in ("title", "brief", "tools", "repo", "visitorLikes"):
                need(f"{p}.{k}", c.get(k), "str")
            st = c.get("stamp")
            if not (isinstance(st, list) and 1 <= len(st) <= 2 and all(_is_str(x) for x in st)):
                E(f"{p}.stamp: one or two short words for the stamp, like [\"Deployed\"].")
            fd = c.get("finds")
            if not (isinstance(fd, list) and 2 <= len(fd) <= 5 and all(_is_str(x) for x in fd)):
                E(f"{p}.finds: between 2 and 5 short findings.")
            if _is_str(c.get("title")) and len(c["title"]) > 28:
                W(f"{p}.title: '{c['title']}' is long. Titles over about 24 characters are shrunk on the whiteboard.")
            lv = c.get("live")
            if lv and not lv.startswith("YOUR_") and not lv.startswith(("http://", "https://")):
                E(f"{p}.live: give a full link starting with https://, or null to hide the button.")
            kind = c.get("exhibit")
            if kind in SAMPLE_EXHIBITS:
                if kind in used:
                    E(f"{p}.exhibit: '{kind}' is already used by another case. Each hand-drawn exhibit can appear once.")
                used.add(kind)
            elif kind == "card":
                img = c.get("image")
                if img:
                    path = os.path.join(base_dir, img)
                    if not os.path.isfile(path):
                        E(f"{p}.image: cannot find '{img}' (looked in {base_dir}).")
                    elif not img.lower().endswith(IMG_OK):
                        E(f"{p}.image: use a PNG, JPEG, WebP or GIF.")
                    else:
                        kb = os.path.getsize(path) / 1024
                        try:
                            gen.image_info(path)
                        except (ValueError, OSError) as e:
                            E(f"{p}.image: {e}.")
                        if kb > 2048:
                            E(f"{p}.image: {kb:.0f} KB is too large; the picture is embedded in the page. Resize it to about 1400 px wide and under 300 KB.")
                        elif kb > 350:
                            W(f"{p}.image: {kb:.0f} KB. It is embedded in the page, so every visitor downloads it. Aim for under 300 KB (WebP is smallest).")
                    if not _is_str(c.get("imageAlt")):
                        E(f"{p}.imageAlt: describe the screenshot in one sentence, for people who cannot see it.")
                else:
                    W(f"{p}: no 'image', so this case shows a sealed placeholder sheet. Add a screenshot with \"image\": \"images/my-project.png\".")
            else:
                E(f"{p}.exhibit: must be \"card\" or one of {', '.join(repr(k) for k in SAMPLE_EXHIBITS)}.")
            b = c.get("board") if isinstance(c.get("board"), dict) else {}
            if b.get("line") and M.width(b["line"], "type", 11.5) > 240:
                W(f"{p}.board.line: too long for the whiteboard card; it will be shrunk.")

    # ---------------------------------------------------------------- toolkit
    kit = sect("toolkit")
    if need("toolkit", kit, "list"):
        if not 1 <= len(kit) <= 6:
            E("toolkit: between 1 and 6 groups.")
        for i, g in enumerate(kit):
            p = f"toolkit[{i}]"
            if not (isinstance(g, dict) and _is_str(g.get("title")) and isinstance(g.get("items"), list) and g["items"]):
                E(f"{p}: needs a 'title' and a list of 'items'.")
                continue
            if g.get("icon") not in gen.ICON:
                E(f"{p}.icon: '{g.get('icon')}' is not an icon. Choose from: {', '.join(sorted(ROOM_ICONS))}.")
            for j, it in enumerate(g["items"]):
                if not (isinstance(it, list) and len(it) == 2 and _is_str(it[0]) and isinstance(it[1], str)):
                    E(f"{p}.items[{j}]: write each item as [\"Name\", \"1 2\"], where the second part lists the cases that used it (or \"\" for none).")
                elif any(t not in [str(n) for n in range(1, CASE_COUNT + 1)] for t in it[1].split()):
                    E(f"{p}.items[{j}]: '{it[1]}' may only name cases 1, 2 or 3, like \"1 3\".")

    # ---------------------------------------------------------------- ledger
    led = sect("ledger")
    if need("ledger", led, "list"):
        if not 3 <= len(led) <= 10:
            E("ledger: between 3 and 10 rows reads best.")
        seen = set()
        for i, r in enumerate(led):
            p = f"ledger[{i}]"
            k = r.get("kind") if isinstance(r, dict) else None
            if k not in LEDGER_KINDS:
                E(f"{p}.kind: must be one of {', '.join(LEDGER_KINDS)}.")
                continue
            if k in ("leetcode", "codeforces", "codechef"):
                if k in seen:
                    E(f"{p}: only one '{k}' row is allowed.")
                seen.add(k)
            if k in ("leetcode", "codeforces"):
                need(f"{p}.rating", r.get("rating"), "int")
            if k == "leetcode":
                t = r.get("topPercent")
                if not (need(f"{p}.topPercent", t, "num") and 0 < t <= 100):
                    E(f"{p}.topPercent: the share of rated users above you, as a number between 0 and 100 (13.47 means the top 13.47 percent).")
            if k == "codechef":
                need(f"{p}.peak", r.get("peak"), "int")
            if k == "rank":
                if need(f"{p}.rank", r.get("rank"), "int") and need(f"{p}.of", r.get("of"), "int") and r["rank"] > r["of"]:
                    E(f"{p}: rank {r['rank']} is larger than the number of participants {r['of']}.")
                for f in ("value", "label", "note"):
                    need(f"{p}.{f}", r.get(f), "str")
            if k == "stat":
                for f in ("value", "label"):
                    need(f"{p}.{f}", r.get(f), "str")

    # ---------------------------------------------------------------- palace, notes
    pal = sect("palace")
    if need("palace", pal, "list"):
        if len(pal) != 6:
            E(f"palace: the floor plan has exactly 6 rooms; you have {len(pal)}.")
        for i, rm in enumerate(pal):
            if not (isinstance(rm, dict) and _is_str(rm.get("name")) and _is_str(rm.get("note"))):
                E(f"palace[{i}]: each room needs a 'name' and a 'note'.")
            elif rm.get("icon") not in ROOM_ICONS:
                E(f"palace[{i}].icon: '{rm.get('icon')}' is not available. Choose from: {', '.join(ROOM_ICONS)}.")
    fn = sect("fieldNotes")
    if need("fieldNotes", fn, "list"):
        if not 1 <= len(fn) <= 5:
            E("fieldNotes: between 1 and 5 notes.")
        for i, n_ in enumerate(fn):
            if not (isinstance(n_, dict) and _is_str(n_.get("label")) and _is_str(n_.get("text"))):
                E(f"fieldNotes[{i}]: each note needs a 'label' and a 'text'.")

    # ---------------------------------------------------------------- the film
    tour = sect("tour")
    if isinstance(tour, dict):
        need("tour.city", tour.get("city"), "str")
        if need("tour.question", tour.get("question"), "str", "the handwritten question on the whiteboard, like 'who is she?'") and len(tour["question"]) > 18:
            W("tour.question: keep it short; it is handwritten at the top of the whiteboard.")
        need("tour.summary", tour.get("summary"), "str")
        dl = tour.get("dialogue")
        if need("tour.dialogue", dl, "list"):
            if len(dl) != 9:
                E(f"tour.dialogue: the film has 9 exchanges; you have {len(dl)}.")
            for i, d in enumerate(dl):
                if pair(f"tour.dialogue[{i}]", d, "one question and one answer"):
                    for j, line in enumerate(d):
                        if len(line) > SUBTITLE_MAX:
                            W(f"tour.dialogue[{i}][{j}]: {len(line)} characters. Subtitles over about {SUBTITLE_MAX} wrap to a second line on phones.")
        sl = tour.get("slips")
        if need("tour.slips", sl, "list"):
            if len(sl) != 4:
                E(f"tour.slips: the whiteboard has 4 slips; you have {len(sl)}.")
            for i, s_ in enumerate(sl):
                if not (isinstance(s_, dict) and _is_str(s_.get("label")) and _is_str(s_.get("value"))):
                    E(f"tour.slips[{i}]: needs a 'label' and a 'value'.")
        mon = tour.get("monitors")
        if need("tour.monitors", mon, "dict"):
            want = {"left": ("label", "value", "note"), "right": ("label", "value", "note"), "commits": ("line1", "line2"), "rank": ("label", "value", "note")}
            for key, fields_ in want.items():
                m = mon.get(key)
                if not isinstance(m, dict):
                    E(f"tour.monitors.{key}: missing.")
                    continue
                for f in fields_:
                    need(f"tour.monitors.{key}.{f}", m.get(f), "str")
            lf = (mon.get("left") or {}).get("fill", .865)
            if not (isinstance(lf, (int, float)) and 0 <= lf <= 1):
                E("tour.monitors.left.fill: a number between 0 and 1 (the length of the bar on the left monitor).")

    # ---------------------------------------------------------------- things that are probably mistakes, not breakage
    if not errors:
        film = json.dumps(P.get("tour", {}), ensure_ascii=False)
        for r in P["ledger"]:
            for label, val in (("rating", r.get("rating")), ("peak", r.get("peak")), ("rank", r.get("rank"))):
                if val is not None and r["kind"] != "stat":
                    forms = {str(val), f"{val:,}"}
                    if not any(f in film for f in forms):
                        W(f"The film never mentions the {r['kind']} {label} {val}. If you changed the ledger, check tour.dialogue, tour.slips and tour.monitors too.")
        sample_left = []
        if person.get("first") != "Pranshu":
            blob = json.dumps(P, ensure_ascii=False)
            for tok in SAMPLE_TOKENS:
                if tok in blob:
                    for path, text in _find(P, tok):
                        sample_left.append(f"{path} still says '{tok}'")
        ph = content.placeholders(P)
        for path, text in ph:
            (E if strict else W)(f"{path}: still the placeholder {text}.")
        for s_ in sample_left[:12]:
            (E if strict else W)(f"{s_}: that is the sample portfolio's text.")
        if len(sample_left) > 12:
            (E if strict else W)(f"...and {len(sample_left) - 12} more places that still hold the sample portfolio's text.")
    return errors, warnings


def _find(obj, token, prefix=""):
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out += _find(v, token, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += _find(v, token, f"{prefix}[{i}]")
    elif isinstance(obj, str) and token in obj:
        out.append((prefix, obj))
    return out
