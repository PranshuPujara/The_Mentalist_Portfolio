#!/usr/bin/env python3
"""Assembles dist/index.html: one self-contained page (fonts inlined, no network needed).

    python3 build.py                          build from ./profile.json into ./dist
    python3 build.py --profile my.json        use another profile
    python3 build.py --out public             write somewhere else
    python3 build.py --check                  validate the profile and stop (nothing is written)
    python3 build.py --strict                 treat leftover YOUR_* placeholders as errors (what the deploy workflow uses)
"""
import argparse
import base64
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content  # noqa: E402
import gen  # noqa: E402
import tour_scene  # noqa: E402
import validate  # noqa: E402

from content import esc, js_str, rich  # noqa: E402

SRC = os.path.join(HERE, "src")
DIST = os.path.join(HERE, "dist")

DARK = ("--desk:#0F0A08;--paper:#F3E9D2;--paper2:#E7D6AE;--ink:#2A2420;--ink2:#5E5142;--burg:#7A1F2B;--red:#D63A48;--gold:#9C7B33;"
        "--goldl:#C9A85A;--rule:#BBA67B;--edge:#B49C6A;--pen:#262B38;--hi:rgba(255,255,255,.35);--shadow:rgba(0,0,0,.66);--grain:.09;"
        "--bar:rgba(15,10,8,.84);--onwall:#F1E6CF;--onwall2:#B7A78A;--onwall-red:#EA6A76;color-scheme:dark;"
        "--pb-bg1:#1f3b3a;--pb-bg2:#0c1819;--pb-suit:#0d1014;--pb-vest:#1b1f27;--pb-shirt:#cfc7b2;--pb-tie:#4a4f59;--pb-skin:#9c7a61;--pb-hair:#6b5230;--pb-mark:#e24b59;")


def read(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


def read_bytes(name):
    with open(os.path.join(SRC, name), "rb") as f:
        return f.read()


def font_css():
    def face(fam, style, fn):
        b = base64.b64encode(read_bytes(fn)).decode()
        return (f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:400;font-display:swap;"
                f"src:url(data:font/woff2;base64,{b}) format('woff2');}}")
    # IM Fell English only ships old-style figures (a "1" looks like an "I", "0" like an "o").
    # A digits-only subset of Special Elite is layered over it via unicode-range, so every
    # numeral in serif text renders as a lining typewriter figure, like numbers on a real case file.
    def digits(style):
        b = base64.b64encode(read_bytes("digits.woff2")).decode()
        return (f"@font-face{{font-family:'PJ Serif';font-style:{style};font-weight:400;font-display:swap;"
                f"src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:U+0030-0039;size-adjust:93%;}}")
    return (face("PJ Serif", "normal", "serif.woff2") + face("PJ Serif", "italic", "serif-italic.woff2") +
            digits("normal") + digits("italic") +
            face("PJ Type", "normal", "type.woff2") + face("PJ Hand", "normal", "hand.woff2"))


# The film's nine exchanges are timed here, in fractions of the scroll; profile.json supplies what is said.
BEAT_TIMES = [(.115, .190), (.200, .275), (.285, .355), (.363, .430), (.438, .505), (.513, .578), (.586, .650), (.658, .722), (.730, .810)]


def config(P):
    """The block the page's script and the stats refresher read."""
    sync = P.get("sync", {})
    return {
        "handles": {k: P["handles"].get(k, "") for k in ("codeforces", "leetcode", "codechef")},
        "statsUrl": "stats.json",
        "ambienceUrl": "rain-thunder.mp3",
        "directCodeforces": bool(sync.get("directCodeforces", True)),
        "refreshMinutes": int(sync.get("refreshMinutes", 10)),
        "deductions": bool(sync.get("deductions", True)),
    }


def seed(P):
    """Figures as last verified by hand, taken from the ledger. updated=null means "not fetched from the platform"."""
    cf = {"rating": None, "maxRating": None, "rank": None, "maxRank": None, "contests": None, "last": None, "updated": None}
    lc = {"rating": None, "maxRating": None, "topPercentage": None, "contests": None, "globalRanking": None, "totalParticipants": None, "solved": None, "updated": None}
    for r in P["ledger"]:
        if r["kind"] == "codeforces":
            cf["rating"], cf["rank"] = r["rating"], gen.cf_rank(r["rating"])
        elif r["kind"] == "leetcode":
            lc["rating"], lc["topPercentage"] = r["rating"], r["topPercent"]
    return {"schema": 1, "codeforces": cf, "leetcode": lc}


def buttons(P, case):
    repo, live, name = case["repo"], case.get("live"), esc(case["title"])
    href = repo if repo.startswith(("http://", "https://")) else f'https://github.com/{P["person"]["github"]}/{repo}'
    out = f'<a class="btn" href="{esc(href)}" aria-label="Open the file, {name} on GitHub">{gen.svgicon("folder")}Open the file</a>'
    if live:
        out += f'<a class="btn btn--ghost" href="{esc(live)}" aria-label="Visit the scene, {name} live site">{gen.svgicon("scene")}Visit the scene</a>'
    return f'<div class="actions">{out}</div>'


def case(n, c, exhibit, actions, kind, flip=False):
    st = "".join(f"<span>{esc(s)}</span>" for s in c["stamp"])
    steps = "".join(f'<li class="step" data-i="{i}"><span>{rich(f, counts=True)}</span></li>' for i, f in enumerate(c["finds"]))
    return f"""
    <article class="case{' case--flip' if flip else ''}" id="case-00{n}" data-step="0" data-ex="{kind}" aria-labelledby="c{n}-t">
      <i class="pin" data-pin></i>
      <header class="ch">
        <div class="ch-row"><h3 id="c{n}-t">{esc(c["title"])}</h3>
          <div class="ch-meta"><span class="cno">Case 00{n}</span><div class="stamp stamp--sm" aria-hidden="true">{st}</div></div></div>
        <p class="cb">{esc(c["brief"])}</p>
      </header>
      <div class="cgrid">
        <ol class="cstory" aria-label="What it does">{steps}</ol>
        {exhibit}
      </div>
      <div class="cfoot"><p class="ctools"><b>Built with</b> {esc(c["tools"])}</p>{actions}</div>
    </article>"""


# The three hand-drawn exhibits that ship with the site. A case can use one of them, or "card" for a plain screenshot of its own.
def exhibit_forgesolve():
    return '<figure class="exhibit" id="ex1" style="--i:0"><i class="pin" aria-hidden="true"></i>' + gen.forge() + '</figure>'


def exhibit_restaurant():
    return ('<figure class="exhibit" id="ex2"><i class="pin" aria-hidden="true"></i>'
            '<div class="tabs" role="tablist" aria-label="Three views of the analysis">'
            '<button type="button" role="tab" id="t-bcg" aria-selected="true" aria-controls="p-bcg">BCG matrix</button>'
            '<button type="button" role="tab" id="t-rfm" aria-selected="false" aria-controls="p-rfm" tabindex="-1">RFM segments</button>'
            '<button type="button" role="tab" id="t-fc" aria-selected="false" aria-controls="p-fc" tabindex="-1">Forecast</button></div>'
            f'<div role="tabpanel" id="p-bcg" aria-labelledby="t-bcg" data-cap="50+ menu items sorted by market growth and relative share. Point at a quadrant.">{gen.bcg()}</div>'
            f'<div role="tabpanel" id="p-rfm" aria-labelledby="t-rfm" hidden data-cap="Customers grouped by how recently and how often they order. Point at a segment.">{gen.rfm()}</div>'
            f'<div role="tabpanel" id="p-fc" aria-labelledby="t-fc" hidden data-cap="Demand forecasting: history in ink, the model’s forecast dashed, its range shaded.">{gen.forecast()}</div>'
            '<p class="cap" id="cap2" aria-live="polite">50+ menu items sorted by market growth and relative share. Point at a quadrant.</p>'
            f'<p class="badge">{gen.svgicon("brain")}<span>An offline AI POS assistant runs on SmolLM2-360M with WebGPU, so it needs no connection to answer.</span></p>'
            '</figure>')


def exhibit_rescuel():
    return ('<figure class="exhibit" id="ex3"><i class="pin" aria-hidden="true"></i>' + gen.crash() +
            '<div class="status" id="st3" data-s="sos"><div class="st"><i aria-hidden="true"></i><span id="stTxt" role="status">SOS alert sent.</span></div>'
            '<button type="button" id="replay">Replay</button></div>'
            '</figure>')


SAMPLE_EXHIBITS = {"forgesolve": exhibit_forgesolve, "restaurant": exhibit_restaurant, "rescuel": exhibit_rescuel}


def cases(P):
    out = ""
    for i, c in enumerate(P["cases"], 1):
        kind = c["exhibit"]
        ex = SAMPLE_EXHIBITS[kind]() if kind in SAMPLE_EXHIBITS else gen.card_exhibit(i, c)
        out += case(i, c, ex, buttons(P, c), kind, flip=(i % 2 == 0))
    return out


def tags(P):
    return "\n      ".join(
        f'<a class="ctag" href="#case-00{i}"><span class="ctag-in"><span class="id">Case 00{i}</span><span class="nm">{esc(c["title"])}</span></span><i class="hole" aria-hidden="true"></i></a>'
        for i, c in enumerate(P["cases"], 1))


def fields(P):
    rows = []
    for f in P["subject"]["fields"]:
        v = esc(f["value"])
        if f.get("circle"):
            v = v.replace(esc(f["circle"]), f'<span class="circled">{esc(f["circle"])}</span>', 1)
        if f.get("note"):
            v += f'<span class="noted">{esc(f["note"])}</span>'
        rows.append(f'<div><dt>{esc(f["label"])}</dt><dd>{v}</dd></div>')
    return "\n          ".join(rows)


def witnesses(P):
    h = P["handles"]
    links = []
    for key, tag, label, url in (("leetcode", "lc", "LeetCode", "https://leetcode.com/u/"), ("codeforces", "cf", "Codeforces", "https://codeforces.com/profile/"),
                                 ("codechef", "cc", "CodeChef", "https://www.codechef.com/users/")):
        if h.get(key):
            links.append(f'<a data-h="{tag}" href="{url}{esc(h[key])}">{label}</a>')
    gh = P["person"].get("github", "")
    if gh and "YOUR_" not in gh:     # the merged-pull-request count is checkable too: a search anyone can open
        links.append(f'<a href="https://github.com/pulls?q=is%3Apr+author%3A{esc(gh)}+is%3Amerged">GitHub pull requests</a>')
    if not links:
        return ""
    return '<p class="witness">Cross-examine the witnesses:\n      ' + ",\n      ".join(links) + ".</p>"


def notes(P):
    out = []
    for i, nt in enumerate(P["fieldNotes"]):
        d = f"{i * .35:g}".lstrip("0") or "0"
        out.append(f'<dt>{esc(nt["label"])}</dt><dd class="wr" style="--d:{d}s">{esc(nt["text"])}</dd>')
    return "\n        ".join(out)


def contact(P):
    p = P["person"]
    btns = []
    if p.get("email"):
        btns.append(f'<a class="btn" href="mailto:{esc(p["email"])}">{gen.svgicon("mail")}Email</a>')
    if p.get("github"):
        btns.append(f'<a class="btn" href="https://github.com/{esc(p["github"])}">{gen.svgicon("git")}GitHub</a>')
    if p.get("linkedin"):
        btns.append(f'<a class="btn" href="https://www.linkedin.com/in/{esc(p["linkedin"])}">{gen.svgicon("in")}LinkedIn</a>')
    if p.get("x"):
        btns.append(f'<a class="btn" href="https://x.com/{esc(p["x"].lstrip("@"))}">{gen.svgicon("x")}X</a>')
    if p.get("instagram"):
        btns.append(f'<a class="btn" href="https://www.instagram.com/{esc(p["instagram"].lstrip("@"))}/">{gen.svgicon("ig")}Instagram</a>')
    if p.get("resume"):
        btns.append(f'<a class="btn btn--ghost" data-newtab href="{esc(p["resume"])}">{gen.svgicon("doc")}Resume</a>')
    return "\n        ".join(btns)


OPENS = "opens in a new tab"
_A = re.compile(r'<a\b([^>]*)>(.*?)</a>', re.S)


def opens_in_new_tab(html):
    """Every link that leaves the page (a web address, or a file such as the resume) opens in a new tab, so a visitor who follows a case, a profile or a live
    demo still has the portfolio waiting where they left it. In-page links (#...) and mailto:/tel: stay as they are. Each such link also tells assistive
    technology: by adding to its aria-label if it has one, or with a visually hidden note if not. main.js applies the same rule to links set at run time."""
    def fix(m):
        attrs, inner = m.group(1), m.group(2)
        h = re.search(r'\bhref="([^"]*)"', attrs)
        if not h or "target=" in attrs:
            return m.group(0)
        href = h.group(1)
        forced = " data-newtab" in attrs
        attrs = attrs.replace(" data-newtab", "")
        if href.startswith(("#", "mailto:", "tel:", "javascript:")) or not (forced or re.match(r"(?i)https?:|//", href) or re.search(r"(?i)\.(pdf|docx?|rtf|txt)(\?|#|$)", href)):
            return m.group(0)
        attrs += ' target="_blank" rel="noopener noreferrer"'
        label = re.search(r'\baria-label="([^"]*)"', attrs)
        if label:
            attrs = attrs.replace(label.group(0), f'aria-label="{label.group(1)}, {OPENS}"')
        else:
            inner += f'<span class="vh"> ({OPENS})</span>'
        return f"<a{attrs}>{inner}</a>"
    return _A.sub(fix, html)


def beats(P):
    lines = []
    for (a, b), (q, r) in zip(BEAT_TIMES, P["tour"]["dialogue"]):
        lines.append(f"    [{a:.3f}".replace("[0.", "[.") + f", {b:.3f}".replace(", 0.", ", .") + f", [{js_str(q)}, {js_str(r)}]],")
    return "\n".join(lines)


def build(P, out_dir):
    css = (read("style.css") + "\n" + read("tour.css") + "\n" + read("rooms.css")).replace("/*DARK*/",
        "@media (prefers-color-scheme:dark){:root:not([data-theme=\"light\"]){" + DARK + "}}\n:root[data-theme=\"dark\"]{" + DARK + "}")
    person, hero, subj = P["person"], P["hero"], P["subject"]
    name = f'{person["first"]} {person["last"]}'
    swaps = {
        "{{NAME}}": esc(name), "{{FIRST}}": esc(person["first"]), "{{LAST}}": esc(person["last"]), "{{INITIALS}}": esc(person["initials"]),
        "{{HERO_TYPED_1}}": esc(hero["typed"][0]), "{{HERO_TYPED_2}}": esc(hero["typed"][1]),
        "{{ROLE_1}}": esc(hero["role"][0]), "{{ROLE_2}}": esc(hero["role"][1]),
        "{{QUOTE_1}}": esc(hero["quote"][0]), "{{QUOTE_2}}": esc(hero["quote"][1]),
        "{{STAMP}}": "".join(f"<span>{esc(w)}</span>" for w in hero["stamp"]), "{{TAPE}}": esc(hero["tape"]),
        "{{TAGS}}": tags(P),
        "{{SUBJECT_LEDE}}": esc(subj["lede"]), "{{FILED_BY}}": esc(subj["filedBy"]), "{{FIELDS}}": fields(P),
        "{{WORDS}}": rich(subj["words"], marks=True), "{{WORDS_CREDIT}}": esc(subj["wordsCredit"]),
        "{{KITPICK}}": "\n      ".join(f'<button type="button" aria-pressed="false" data-f="{i}">00{i} {esc(c["title"])}</button>' for i, c in enumerate(P["cases"], 1)),
        "{{WITNESSES}}": witnesses(P), "{{NOTES}}": notes(P), "{{CONTACT}}": contact(P),
        "{{MAIL}}": f'<p class="mail">{esc(person["email"])}</p>' if person.get("email") else "",
        "{{FINGERPRINT}}": gen.fingerprint(), "{{PRINT_BACK}}": gen.print_back(), "{{CASES}}": cases(P), "{{KIT}}": gen.kit(), "{{LEDGER}}": gen.ledger(),
        "{{CUP}}": gen.cup(), "{{TEAR}}": gen.tear(), "{{TOUR}}": tour_scene.tour_html(), "{{PALACE}}": gen.palace(),
    }
    body = read("body.html")
    for k, v in swaps.items():
        body = body.replace(k, v)
    assert "{{" not in body, "unfilled placeholder"
    body = opens_in_new_tab(body)
    titles = "{ " + ", ".join(f"{i}: {js_str(c['title'])}" for i, c in enumerate(P["cases"], 1)) + " }"
    likes = "{ " + ", ".join(f"{i}: {js_str(c['visitorLikes'])}" for i, c in enumerate(P["cases"], 1)) + " }"
    tourjs = re.sub(r"\{\{\s*BEATS\s*\}\}", lambda _: beats(P), read("tour.js"))
    mainjs = re.sub(r"\{\{\s*TITLES\s*\}\}", lambda _: titles, read("main.js"))
    mainjs = re.sub(r"\{\{\s*LIKES\s*\}\}", lambda _: likes, mainjs)
    initials = person["initials"].replace("&", "").replace("<", "").replace(">", "")
    title, desc = esc(P["site"]["title"]), esc(P["site"]["description"])
    # link previews need an absolute address and a picture the crawler can fetch, so they switch on with site.url
    url = P["site"].get("url", "").strip() or os.environ.get("SITE_URL", "").strip()   # the deploy workflow passes the Pages address in SITE_URL
    og_file = os.path.join(content.base_dir(), "images", "og.jpg")
    has_og = bool(url) and os.path.isfile(og_file)
    if url:
        base = esc(url if url.endswith("/") else url + "/")
        share = f'<link rel="canonical" href="{base}">\n<meta property="og:url" content="{base}">\n'
    else:
        share = ""
    if has_og:
        share += (f'<meta property="og:image" content="{base}og.jpg">\n<meta property="og:image:width" content="1200">\n'
                  f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{title}">\n'
                  f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="{base}og.jpg">\n')
    else:
        share += '<meta name="twitter:card" content="summary">\n'
    # browser-tab icon: the person's own logo when present, served beside the page so index.html stays light; otherwise the initials seal
    logo_src = next((os.path.join(content.base_dir(), "images", n) for n in ("logo.png", "logo.jpg", "logo.jpeg")
                     if os.path.isfile(os.path.join(content.base_dir(), "images", n))), None)
    logo_name = ("logo" + os.path.splitext(logo_src)[1].lower()) if logo_src else None
    tab_icon = logo_name or gen.brand_favicon(P["person"]["initials"])
    # Microsoft Clarity analytics, on for every build of this project
    analytics = (
        '<script type="text/javascript">\n'
        '(function(c,l,a,r,i,t,y){\n'
        '    c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};\n'
        '    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;\n'
        '    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);\n'
        '})(window, document, "clarity", "script", "zs4x0s05ud");\n'
        '</script>\n'
    )
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0F0A08">
<meta name="color-scheme" content="dark light">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{title}">
<meta property="og:locale" content="en">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
{share}<link rel="icon" href="{tab_icon}">
<script>try{{document.documentElement.classList.add('js');var t=localStorage.getItem('pj-theme')||'light';document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}
try{{if(!location.hash&&!matchMedia('(prefers-reduced-motion:reduce)').matches)document.documentElement.classList.add('has-tour','tour-on')}}catch(e){{}}</script>
<style>
{css}
</style>
{analytics}</head>
<body>
{body}
<style>
{font_css()}
</style>
<script type="application/json" id="cfg">{json.dumps(config(P), indent=1)}</script>
<script type="application/json" id="stats-seed">{json.dumps(seed(P))}</script>
<script>
{tourjs}
</script>
<script>
{mainjs}
</script>
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js"></script>
</body>
</html>
"""
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {out}  {os.path.getsize(out)/1024:.0f} KB")
    shutil.copyfile(os.path.join(SRC, "rain-thunder.mp3"), os.path.join(out_dir, "rain-thunder.mp3"))   # the tour's sound bed: fetched only when a visitor turns sound on, so the page itself stays light
    if logo_name:
        shutil.copyfile(logo_src, os.path.join(out_dir, logo_name))   # the browser-tab icon, kept outside index.html
    if has_og:
        shutil.copyfile(og_file, os.path.join(out_dir, "og.jpg"))
    # the starting stats file: identical to the embedded seed, so a fresh deploy shows the same figures either way
    with open(os.path.join(out_dir, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(seed(P), f, indent=1)
        f.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the portfolio into one self-contained index.html.")
    ap.add_argument("--profile", help="path to the profile JSON (default: profile.json next to build.py)")
    ap.add_argument("--out", default=DIST, help="output folder (default: dist)")
    ap.add_argument("--check", action="store_true", help="validate the profile and stop")
    ap.add_argument("--strict", action="store_true", help="treat leftover YOUR_* placeholders as errors")
    a = ap.parse_args(argv)
    try:
        P = content.load(a.profile)
    except content.ProfileError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    errors, warnings = validate.validate(P, content.base_dir(), strict=a.strict)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        print(f"\n{len(errors)} problem(s) in {content.path()}. Fix them and run the build again.", file=sys.stderr)
        return 1
    if a.check:
        print(f"{content.path()} looks good" + (f" ({len(warnings)} warning(s))" if warnings else "."))
        return 0
    build(P, os.path.abspath(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())