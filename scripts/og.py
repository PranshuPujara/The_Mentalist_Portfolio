#!/usr/bin/env python3
"""Draw the 1200x630 link-preview card (images/og.jpg) from profile.json.

    pip install playwright && playwright install chromium
    python3 scripts/og.py [--profile profile.json] [--out images/og.jpg]

Link previews (WhatsApp, LinkedIn, Slack, X) show this image when someone shares your address.
It only needs redrawing when your name, role line or title changes.
"""
import argparse, base64, html, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def font(name):
    with open(os.path.join(ROOT, "src", name), "rb") as f:
        return "data:font/woff2;base64," + base64.b64encode(f.read()).decode()


def card(P):
    e = lambda s: html.escape(s or "")
    person, hero = P["person"], P["hero"]
    role = " ".join(hero.get("role", [])[:1])
    tape = hero.get("tape", "")
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:S;src:url({font('serif.woff2')})}}
@font-face{{font-family:SI;src:url({font('serif-italic.woff2')})}}
@font-face{{font-family:T;src:url({font('type.woff2')})}}
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;background:#0F0A08;color:#F1E6CF;overflow:hidden;position:relative;font-family:S}}
.glow{{position:absolute;inset:0;background:radial-gradient(900px 420px at 78% 8%,rgba(201,168,90,.16),transparent 70%),radial-gradient(700px 500px at 0% 110%,rgba(122,31,43,.34),transparent 70%)}}
.paper{{position:absolute;left:72px;top:72px;right:72px;bottom:72px;border:1px solid rgba(201,168,90,.45);padding:56px 64px;display:flex;flex-direction:column}}
.typed{{font:22px/1 T;color:#C9A85A;letter-spacing:.04em}}
h1{{margin-top:auto;font:400 118px/.94 S;letter-spacing:-.01em}}
h1 span{{display:block}}
h1 .bar{{display:inline-block;height:.58em;width:2.6em;background:#050302;border-radius:2px;margin-right:.18em;vertical-align:-.02em;position:relative;top:-.04em}}
.role{{margin-top:30px;font:italic 34px/1.2 SI;color:#E4D6B6}}
.tape{{position:absolute;right:64px;top:56px;font:20px/1 T;color:#C9A85A;border:1px solid rgba(201,168,90,.55);padding:10px 16px;transform:rotate(2deg)}}
.seal{{position:absolute;right:64px;bottom:56px;width:92px;height:92px;border-radius:50%;border:2px solid #C9A85A;display:grid;place-items:center;font:italic 36px SI;color:#C9A85A}}
.seal:before{{content:"";position:absolute;inset:7px;border-radius:50%;border:1px solid rgba(201,168,90,.6)}}
</style><body><div class=glow></div><div class=paper>
<p class=typed>{e((hero.get('typed') or ['Case file.'])[0])}</p><p class=tape>{e(tape)}</p>
<h1><span>{e(person['first'])}</span><span>{e(person['last'])}</span></h1>
<p class=role>{e(role)}</p><div class=seal>{e(person['initials'])}</div></div></body>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", default=os.path.join(ROOT, "profile.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "images", "og.jpg"))
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright is not installed: pip install playwright && playwright install chromium")
    P = json.load(open(a.profile, encoding="utf-8"))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        pg.set_content(card(P)); pg.wait_for_timeout(300)
        pg.screenshot(path=a.out, type="jpeg", quality=88)
        b.close()
    print(f"wrote {a.out}  {os.path.getsize(a.out)/1024:.0f} KB")


if __name__ == "__main__":
    main()
