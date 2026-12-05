"""The bureau, drawn as paper cut-outs. Every piece is an SVG string; tour_html() places them as CSS-3D planes and billboards.
All figures are original, faceless, rim-lit silhouettes. Seeded, so builds are reproducible."""
import math
import random

import content
import metrics as M
from content import xesc

INK = "#0d0806"
RIM = "#f0b868"
FLOOR_Y, CEIL_Y, HALF = 300, -420, 900
Z_NEAR, Z_FAR = 200, -3500
PERSP = 900

# ------------------------------------------------------------------ shared gradients (ids are document-wide, hence the t- prefix)
JK = {  # jacket: (light, dark, mid)
    "navy": ("#3a4256", "#1b2030", "#2c3446"), "burg": ("#6a2a38", "#34131c", "#4c1d29"),
    "olive": ("#465038", "#232a19", "#353d29"), "slate": ("#505860", "#272b31", "#3b4148"),
    "brown": ("#6a4a34", "#33241a", "#4b3425"), "char": ("#413a36", "#1c1816", "#2e2825"),
    "teal": ("#2f5a5a", "#142a2c", "#214242"), "mustard": ("#8a6a2a", "#42310f", "#64491a"),
}


def defs():
    g = []
    for k, (a, b, _) in JK.items():
        g.append(f'<linearGradient id="tj-{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    g += [
        '<linearGradient id="tw-wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5c3a"/><stop offset="1" stop-color="#4a2e1b"/></linearGradient>',
        '<linearGradient id="tw-top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b98652"/><stop offset="1" stop-color="#8a5c3a"/></linearGradient>',
        '<linearGradient id="tm-metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9aa3a8"/><stop offset=".5" stop-color="#c9d0d2"/><stop offset="1" stop-color="#7d868b"/></linearGradient>',
        '<linearGradient id="tm-dark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3c4146"/><stop offset="1" stop-color="#1f2326"/></linearGradient>',
        '<linearGradient id="tg-night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101a33"/><stop offset=".55" stop-color="#27385e"/><stop offset="1" stop-color="#5a5a78"/></linearGradient>',
        '<linearGradient id="tg-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9ec2d6" stop-opacity=".30"/><stop offset=".5" stop-color="#6e94ab" stop-opacity=".12"/><stop offset="1" stop-color="#9ec2d6" stop-opacity=".26"/></linearGradient>',
        '<radialGradient id="tl-glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".95"/><stop offset=".35" stop-color="#f0a850" stop-opacity=".35"/><stop offset="1" stop-color="#f0a850" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="tl-cool" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#bfe8ee" stop-opacity=".55"/><stop offset="1" stop-color="#bfe8ee" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="tl-shadow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000" stop-opacity=".62"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>',
        '<linearGradient id="tb-board" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f1ead9"/><stop offset="1" stop-color="#d9cfb6"/></linearGradient>',
        '<linearGradient id="tp-paper" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6eedb"/><stop offset="1" stop-color="#e9d9b3"/></linearGradient>',
        '<linearGradient id="tp-blind" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8cfb8"/><stop offset="1" stop-color="#a99d82"/></linearGradient>',
        '<pattern id="tx-brick" width="72" height="48" patternUnits="userSpaceOnUse">'
        '<rect width="72" height="48" fill="#6e382d"/>'
        '<rect x="1" y="1" width="34" height="22" fill="#7c4034"/><rect x="37" y="1" width="34" height="22" fill="#6a352b"/>'
        '<rect x="-17" y="25" width="34" height="22" fill="#6f3a2e"/><rect x="19" y="25" width="34" height="22" fill="#81453a"/><rect x="55" y="25" width="34" height="22" fill="#6a352b"/>'
        '<path d="M0 .5H72M0 24.5H72M0 48H72" stroke="#2a1410" stroke-width="2" opacity=".55"/></pattern>',
        '<pattern id="tx-wall" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="#2b211b"/>'
        '<path d="M0 20H40" stroke="#0000" /><circle cx="9" cy="11" r="1" fill="#fff" opacity=".03"/><circle cx="27" cy="29" r="1" fill="#fff" opacity=".03"/></pattern>',
    ]
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>' + "".join(g) + "</defs></svg>"


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def lit(d, fill, rim=True, extra=""):
    """A path with a thin rim light offset up and to the left, the cut-out look."""
    out = f'<path d="{d}" fill="{RIM}" opacity=".5" transform="translate(-1.6 -1.8)"/>' if rim else ""
    return out + f'<path d="{d}" fill="{fill}" {extra}/>'


# ------------------------------------------------------------------ heads
SKINS = ["#7d5744", "#9a6c52", "#5e4033", "#b98462", "#6b4a3a", "#8d6249"]


def head_front(cx, cy, hair="#1a120e", style="short", skin="#7d5744"):
    s = lit(f"M{n(cx-16.5)} {n(cy)}a16.5 20 0 1 0 33 0a16.5 20 0 1 0 -33 0Z", skin)
    s += f'<path d="M{n(cx-15)} {n(cy+5)}Q{n(cx)} {n(cy+27)} {n(cx+15)} {n(cy+5)}Q{n(cx)} {n(cy+21)} {n(cx-15)} {n(cy+5)}Z" fill="#000" opacity=".25"/>'
    H = {
        "short": f"M{n(cx-18)} {n(cy-1)}Q{n(cx-21)} {n(cy-27)} {n(cx)} {n(cy-27)}Q{n(cx+21)} {n(cy-27)} {n(cx+18)} {n(cy-1)}Q{n(cx+12)} {n(cy-14)} {n(cx)} {n(cy-13)}Q{n(cx-12)} {n(cy-14)} {n(cx-18)} {n(cy-1)}Z",
        "pony": f"M{n(cx-18)} {n(cy)}Q{n(cx-21)} {n(cy-27)} {n(cx)} {n(cy-27)}Q{n(cx+21)} {n(cy-27)} {n(cx+18)} {n(cy)}Q{n(cx+12)} {n(cy-15)} {n(cx)} {n(cy-14)}Q{n(cx-12)} {n(cy-15)} {n(cx-18)} {n(cy)}Z",
        "bob": f"M{n(cx-21)} {n(cy+14)}Q{n(cx-26)} {n(cy-28)} {n(cx)} {n(cy-28)}Q{n(cx+26)} {n(cy-28)} {n(cx+21)} {n(cy+14)}L{n(cx+15)} {n(cy+13)}Q{n(cx+17)} {n(cy-10)} {n(cx)} {n(cy-12)}Q{n(cx-17)} {n(cy-10)} {n(cx-15)} {n(cy+13)}Z",
        "long": f"M{n(cx-22)} {n(cy+44)}Q{n(cx-28)} {n(cy-28)} {n(cx)} {n(cy-28)}Q{n(cx+28)} {n(cy-28)} {n(cx+22)} {n(cy+44)}L{n(cx+13)} {n(cy+40)}Q{n(cx+17)} {n(cy-9)} {n(cx)} {n(cy-12)}Q{n(cx-17)} {n(cy-9)} {n(cx-13)} {n(cy+40)}Z",
        "bun": f"M{n(cx-18)} {n(cy)}Q{n(cx-21)} {n(cy-27)} {n(cx)} {n(cy-27)}Q{n(cx+21)} {n(cy-27)} {n(cx+18)} {n(cy)}Q{n(cx+12)} {n(cy-15)} {n(cx)} {n(cy-14)}Q{n(cx-12)} {n(cy-15)} {n(cx-18)} {n(cy)}ZM{n(cx-8)} {n(cy-28)}a8 8 0 1 1 16 0a8 8 0 1 1 -16 0Z",
        "curly": "".join(f"M{n(cx+dx-8)} {n(cy+dy)}a8 8 0 1 1 16 0a8 8 0 1 1 -16 0Z" for dx, dy in [(-14, -10), (-6, -21), (6, -21), (14, -10), (-17, 1), (17, 1), (0, -14)]),
        "bald": "",
    }
    if H.get(style):
        s += lit(H[style], hair, rim=True)
    return s


def head_back(cx, cy, hair="#1a120e", style="short", skin="#7d5744"):
    base = f"M{n(cx-18)} {n(cy+2)}a18 22 0 1 0 36 0a18 22 0 1 0 -36 0Z"
    s = lit(base, hair)
    if style in ("pony", "long"):
        s += lit(f"M{n(cx-6)} {n(cy+14)}Q{n(cx-10)} {n(cy+50)} {n(cx)} {n(cy+58)}Q{n(cx+10)} {n(cy+50)} {n(cx+6)} {n(cy+14)}Z", hair)
    if style == "bald":
        s = lit(base, skin)
    s += f'<path d="M{n(cx-6)} {n(cy+20)}h12v10h-12z" fill="{skin}"/>'
    return s


# ------------------------------------------------------------------ bodies
def bust(cx, base, jk="navy", hair="#1a120e", hs="short", skin="#7d5744", back=False, tie=None, wide=1.0, cls="", glasses=False):
    """Head and torso to the desk line. back=True is over-the-shoulder."""
    sh = base - 96
    wt, wb = 92 * wide, 106 * wide
    d = (f"M{n(cx-wb/2)} {n(base)}L{n(cx-wt/2)} {n(sh+16)}Q{n(cx-wt/2)} {n(sh)} {n(cx-wt/2+18)} {n(sh)}L{n(cx+wt/2-18)} {n(sh)}"
         f"Q{n(cx+wt/2)} {n(sh)} {n(cx+wt/2)} {n(sh+16)}L{n(cx+wb/2)} {n(base)}Z")
    s = f'<g class="{cls}" style="transform-origin:{n(cx)}px {n(base)}px">' + lit(d, f"url(#tj-{jk})")
    if not back:
        s += f'<path d="M{n(cx-12)} {n(sh)}L{n(cx)} {n(sh+30)}L{n(cx+12)} {n(sh)}Z" fill="#d9cfb8"/>'
        s += f'<rect x="{n(cx-7)}" y="{n(sh-13)}" width="14" height="16" fill="{skin}"/>'
        if tie:
            s += f'<path d="M{n(cx-4)} {n(sh+8)}L{n(cx+4)} {n(sh+8)}L{n(cx+6)} {n(sh+52)}L{n(cx)} {n(sh+60)}L{n(cx-6)} {n(sh+52)}Z" fill="{tie}"/>'
        s += f'<g class="hd" style="transform-origin:{n(cx)}px {n(sh-6)}px">' + head_front(cx, sh - 36, hair, hs, skin)
        if glasses:
            s += f'<path d="M{n(cx-13)} {n(sh-40)}h10M{n(cx+3)} {n(sh-40)}h10" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>'
        s += "</g>"
    else:
        s += f'<path d="M{n(cx-wt/2+6)} {n(sh+10)}Q{n(cx)} {n(sh+22)} {n(cx+wt/2-6)} {n(sh+10)}" fill="none" stroke="#000" stroke-opacity=".28" stroke-width="3"/>'
        s += f'<g class="hd" style="transform-origin:{n(cx)}px {n(sh-6)}px">' + head_back(cx, sh - 36, hair, hs, skin) + "</g>"
    return s + "</g>"


def limb(pts, color, w=19, cls="", origin=None, hand=None, skin="#7d5744"):
    d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts)
    st = f'style="transform-origin:{n(origin[0])}px {n(origin[1])}px"' if origin else ""
    s = f'<g class="{cls}" {st}>'
    s += f'<path d="{d}" fill="none" stroke="{RIM}" stroke-opacity=".5" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" transform="translate(-1.4 -1.6)"/>'
    s += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    if hand:
        s += f'<circle cx="{n(pts[-1][0])}" cy="{n(pts[-1][1])}" r="{n(hand)}" fill="{skin}"/>'
    return s + "</g>"


def stand(cx, base, jk="navy", hair="#1a120e", hs="short", skin="#7d5744", pants="#1d1a1f", pose="down", cls="", skirt=False, tie=None, prop="", walk=False, flip=False):
    """Standing figure. base = floor line. Poses: down, point, phone, hold, mug, arms (crossed), write."""
    mid = JK[jk][2]
    top = base - 290
    s = f'<g class="{cls}" style="transform-origin:{n(cx)}px {n(base)}px">'
    # legs
    if skirt:
        s += lit(f"M{n(cx-34)} {n(base-62)}L{n(cx-40)} {n(base-18)}L{n(cx+40)} {n(base-18)}L{n(cx+34)} {n(base-62)}Z", pants)
        s += f'<rect x="{n(cx-14)}" y="{n(base-20)}" width="9" height="20" fill="#2a1d18"/><rect x="{n(cx+5)}" y="{n(base-20)}" width="9" height="20" fill="#2a1d18"/>'
    else:
        gl = ' class="leg-a"' if walk else ""
        gr = ' class="leg-b"' if walk else ""
        s += f'<g{gl} style="transform-origin:{n(cx-12)}px {n(base-150)}px">' + lit(f"M{n(cx-27)} {n(base-150)}L{n(cx-21)} {n(base-8)}L{n(cx-5)} {n(base-8)}L{n(cx-2)} {n(base-150)}Z", pants) + f'<path d="M{n(cx-25)} {n(base-8)}h22v8h-26z" fill="#0d0806"/></g>'
        s += f'<g{gr} style="transform-origin:{n(cx+12)}px {n(base-150)}px">' + lit(f"M{n(cx+2)} {n(base-150)}L{n(cx+5)} {n(base-8)}L{n(cx+21)} {n(base-8)}L{n(cx+27)} {n(base-150)}Z", pants) + f'<path d="M{n(cx+3)} {n(base-8)}h26v8h-22z" fill="#0d0806"/></g>'
    # torso
    ln = base - 118 if not skirt else base - 100
    d = (f"M{n(cx-30)} {n(ln)}L{n(cx-40)} {n(top+22)}Q{n(cx-41)} {n(top)} {n(cx-22)} {n(top)}L{n(cx+22)} {n(top)}Q{n(cx+41)} {n(top)} {n(cx+40)} {n(top+22)}L{n(cx+30)} {n(ln)}Z")
    s += lit(d, f"url(#tj-{jk})")
    s += f'<path d="M{n(cx-11)} {n(top)}L{n(cx)} {n(top+34)}L{n(cx+11)} {n(top)}Z" fill="#d9cfb8"/><rect x="{n(cx-7)}" y="{n(top-12)}" width="14" height="16" fill="{skin}"/>'
    if tie:
        s += f'<path d="M{n(cx-4)} {n(top+10)}L{n(cx+4)} {n(top+10)}L{n(cx+6)} {n(top+70)}L{n(cx)} {n(top+80)}L{n(cx-6)} {n(top+70)}Z" fill="{tie}"/>'
    s += f'<g class="hd" style="transform-origin:{n(cx)}px {n(top-6)}px">' + head_front(cx, top - 33, hair, hs, skin) + "</g>"
    # arms
    L, R = (cx - 38, top + 14), (cx + 38, top + 14)
    if pose == "down":
        s += limb([L, (cx - 46, top + 78), (cx - 44, top + 130)], mid, hand=8, skin=skin) + limb([R, (cx + 46, top + 78), (cx + 44, top + 130)], mid, hand=8, skin=skin)
    elif pose == "point":
        s += limb([L, (cx - 46, top + 78), (cx - 42, top + 128)], mid, hand=8, skin=skin)
        s += limb([R, (cx + 74, top + 36), (cx + 122, top + 4)], mid, cls="an-point", origin=R, hand=8, skin=skin)
    elif pose == "phone":
        s += limb([L, (cx - 46, top + 80), (cx - 40, top + 132)], mid, hand=8, skin=skin)
        s += limb([R, (cx + 56, top + 46), (cx + 22, top - 30)], mid, hand=8, skin=skin) + f'<rect x="{n(cx+14)}" y="{n(top-52)}" width="9" height="38" rx="4" fill="#15110f" transform="rotate(-8 {n(cx+18)} {n(top-30)})"/>'
    elif pose == "hold":
        s += limb([L, (cx - 40, top + 78), (cx - 6, top + 96)], mid, hand=8, skin=skin) + limb([R, (cx + 40, top + 78), (cx + 8, top + 100)], mid, hand=8, skin=skin)
    elif pose == "mug":
        s += limb([L, (cx - 46, top + 80), (cx - 42, top + 132)], mid, hand=8, skin=skin)
        s += limb([R, (cx + 50, top + 70), (cx + 22, top + 86)], mid, hand=8, skin=skin) + mug(cx + 22, top + 94, steam=True)
    elif pose == "arms":
        s += limb([L, (cx - 44, top + 76), (cx + 14, top + 92)], mid, hand=8, skin=skin) + limb([R, (cx + 44, top + 76), (cx - 14, top + 98)], mid, hand=8, skin=skin)
    elif pose == "chin":
        s += limb([L, (cx - 40, top + 78), (cx + 14, top + 94)], mid, hand=8, skin=skin)
        s += limb([R, (cx + 52, top + 70), (cx + 10, top - 2)], mid, cls="an-chin", origin=(cx + 52, top + 70), hand=8, skin=skin)
    elif pose == "write":
        s += limb([L, (cx - 44, top + 78), (cx - 14, top + 100)], mid, hand=8, skin=skin)
        s += limb([R, (cx + 50, top + 60), (cx + 96, top + 18)], mid, cls="an-write", origin=R, hand=8, skin=skin)
    s += prop
    return s + "</g>"


# ------------------------------------------------------------------ props
def mug(x, y, steam=False, col="#e8dcc0"):
    s = f'<path d="M{n(x-8)} {n(y-14)}h16v14q0 5 -5 5h-6q-5 0 -5 -5z" fill="{col}"/><path d="M{n(x+8)} {n(y-10)}q8 0 7 6t-7 5" fill="none" stroke="{col}" stroke-width="3"/>'
    s += f'<ellipse cx="{n(x)}" cy="{n(y-14)}" rx="8" ry="2.2" fill="#3a2418"/>'
    if steam:
        s += f'<g class="steam"><path d="M{n(x-3)} {n(y-18)}q-5 -7 0 -13t0 -12" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2" stroke-linecap="round"/><path d="M{n(x+3)} {n(y-18)}q5 -7 0 -13t0 -12" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="2" stroke-linecap="round"/></g>'
    return s


def papers(x, y, w=70, tilt=-4, n_=3):
    s = ""
    for i in range(n_):
        s += f'<rect x="{n(x)}" y="{n(y-i*3)}" width="{w}" height="9" fill="#efe6d0" stroke="#0005" stroke-width=".6" transform="rotate({tilt+i*2} {n(x+w/2)} {n(y)})"/>'
    return s


def lamp(x, y, flip=False):
    sg = -1 if flip else 1
    return (f'<path d="M{n(x)} {n(y)}l{n(18*sg)} -42l{n(30*sg)} -8" fill="none" stroke="#1b1b1b" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{n(x+46*sg)} {n(y-56)}l{n(22*sg)} 4l{n(-8*sg)} 16z" fill="#2b2b2b"/><path d="M{n(x+54*sg)} {n(y-52)}l{n(8*sg)} 14" stroke="{RIM}" stroke-width="2" opacity=".6"/>'
            f'<ellipse cx="{n(x+60*sg)}" cy="{n(y-26)}" rx="30" ry="14" fill="url(#tl-glow)" opacity=".7"/>'
            f'<rect x="{n(x-12)}" y="{n(y-4)}" width="24" height="6" rx="2" fill="#1b1b1b"/>')


def keyboard(x, y, w=84):
    return f'<path d="M{n(x)} {n(y)}l{n(w)} 0l-6 -9l{n(-w+12)} 0z" fill="#2a2d30"/><path d="M{n(x+6)} {n(y-4)}h{n(w-12)}" stroke="#555a5e" stroke-dasharray="3 2" stroke-width="2"/>'


def deskphone(x, y, rings=False):
    s = f'<path d="M{n(x)} {n(y)}h34l-4 -14h-26z" fill="#262a2e"/><rect x="{n(x+4)}" y="{n(y-20)}" width="26" height="7" rx="3" fill="#15171a"/>'
    if rings:
        s += '<g class="ring">' + "".join(f'<path d="M{n(x+40+i*9)} {n(y-34-i*5)}q8 -8 0 -16" fill="none" stroke="{RIM}" stroke-width="2.4" stroke-linecap="round"/>' for i in range(2)) + "</g>"
    return s


# ------------------------------------------------------------------ monitors and what is on them
def _mon(key):
    return content.get()["tour"]["monitors"][key]


def screen_dash(x, y, w, h):
    L, R = _mon("left"), _mon("right")
    lv = M.fit(L["value"], "type", 34, w - 92)
    rv = M.fit(R["value"], "type", 22, 66)
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#0c1a1f"/>'
            f'<text x="{n(x+10)}" y="{n(y+18)}" font-family="PJ Type" font-size="10" fill="#79c9c1">{xesc(L["label"])}</text>'
            f'<text x="{n(x+10)}" y="{n(y+52)}" font-family="PJ Type" font-size="{lv:g}" fill="#f1f6f0">{xesc(L["value"])}</text>'
            f'<rect x="{n(x+10)}" y="{n(y+62)}" width="{n(w-20)}" height="7" fill="#20383d"/><rect x="{n(x+10)}" y="{n(y+62)}" width="{n((w-20)*L.get("fill", .865))}" height="7" fill="#79c9c1"/>'
            f'<text x="{n(x+10)}" y="{n(y+84)}" font-family="PJ Type" font-size="9" fill="#9fb8b6">{xesc(L["note"])}</text>'
            f'<text x="{n(x+w-76)}" y="{n(y+18)}" font-family="PJ Type" font-size="{M.fit(R["label"], "type", 10, 70):g}" fill="#e6b872">{xesc(R["label"])}</text>'
            f'<text x="{n(x+w-76)}" y="{n(y+40)}" font-family="PJ Type" font-size="{rv:g}" fill="#f1f6f0">{xesc(R["value"])}</text>'
            f'<text x="{n(x+w-76)}" y="{n(y+54)}" font-family="PJ Type" font-size="9" fill="#e6b872">{xesc(R["note"])}</text>')


def screen_commits(x, y, w, h):
    rnd = random.Random(5)
    s = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#0c141a"/>'
    cols = int((w - 16) // 9)
    for c in range(cols):
        for r_ in range(6):
            a = rnd.choice([.15, .15, .3, .55, .85, 1])
            s += f'<rect x="{n(x+8+c*9)}" y="{n(y+10+r_*9)}" width="7" height="7" fill="#5ee08a" opacity="{a}"/>'
    C_ = _mon("commits")
    s += (f'<text x="{n(x+8)}" y="{n(y+h-26)}" font-family="PJ Type" font-size="{M.fit(C_["line1"], "type", 12, w - 16):g}" fill="#f1f6f0">{xesc(C_["line1"])}</text>'
          f'<text x="{n(x+8)}" y="{n(y+h-11)}" font-family="PJ Type" font-size="{M.fit(C_["line2"], "type", 9, w - 16):g}" fill="#9fb8b6">{xesc(C_["line2"])}</text>')
    return s


def screen_rank(x, y, w, h):
    K = _mon("rank")
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#14100c"/>'
            f'<text x="{n(x+10)}" y="{n(y+18)}" font-family="PJ Type" font-size="{M.fit(K["label"], "type", 10, w - 20):g}" fill="#e6b872">{xesc(K["label"])}</text>'
            f'<text x="{n(x+10)}" y="{n(y+60)}" font-family="PJ Type" font-size="{M.fit(K["value"], "type", 40, w - 20):g}" fill="#f1f6f0">{xesc(K["value"])}</text>'
            f'<text x="{n(x+10)}" y="{n(y+80)}" font-family="PJ Type" font-size="{M.fit(K["note"], "type", 11, w - 20):g}" fill="#9fb8b6">{xesc(K["note"])}</text>')


def screen_map(x, y, w, h):
    s = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#0f1a16"/>'
    for i in range(1, 6):
        s += f'<path d="M{n(x)} {n(y+i*h/6)}H{n(x+w)}M{n(x+i*w/6)} {n(y)}V{n(y+h)}" stroke="#21382f" stroke-width="1"/>'
    s += f'<path d="M{n(x)} {n(y+h*.7)}Q{n(x+w*.4)} {n(y+h*.2)} {n(x+w*.7)} {n(y+h*.55)}T{n(x+w)} {n(y+h*.3)}" fill="none" stroke="#3f6b57" stroke-width="3"/>'
    s += f'<circle cx="{n(x+w*.62)}" cy="{n(y+h*.48)}" r="6" fill="#e3434f"/><circle cx="{n(x+w*.62)}" cy="{n(y+h*.48)}" r="12" fill="none" stroke="#e3434f" opacity=".5" class="pulse"/>'
    city = content.get()["tour"]["city"]
    s += f'<text x="{n(x+8)}" y="{n(y+h-10)}" font-family="PJ Type" font-size="{M.fit(city, "type", 11, w - 16):g}" fill="#cfe4d8">{xesc(city)}</text>'
    return s


def screen_code(x, y, w, h, seed=3):
    rnd = random.Random(seed)
    s = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#10141b"/>'
    yy = y + 10
    while yy < y + h - 8:
        ind = rnd.choice([0, 0, 12, 12, 24])
        xx = x + 8 + ind
        for _ in range(rnd.randint(1, 3)):
            ww = rnd.randint(14, 46)
            if xx + ww > x + w - 6:
                break
            s += f'<rect x="{n(xx)}" y="{n(yy)}" width="{ww}" height="4" rx="1" fill="{rnd.choice(["#7fb2ff", "#f0b868", "#9be09b", "#d9d3c4", "#e0707c"])}" opacity=".85"/>'
            xx += ww + 6
        yy += 9
    return s


def monitor_front(x, y, w, h, content, glow=True):
    s = ""
    if glow:
        s += f'<ellipse cx="{n(x+w/2)}" cy="{n(y+h/2)}" rx="{n(w*.85)}" ry="{n(h*.8)}" fill="url(#tl-cool)" opacity=".55"/>'
    s += f'<rect x="{n(x-5)}" y="{n(y-5)}" width="{n(w+10)}" height="{n(h+10)}" rx="4" fill="url(#tm-dark)" stroke="#000" stroke-width="1.5"/>'
    s += f'<g class="scr">{content}</g>'
    s += f'<rect x="{n(x+w/2-6)}" y="{n(y+h+5)}" width="12" height="16" fill="#25292c"/><rect x="{n(x+w/2-26)}" y="{n(y+h+19)}" width="52" height="6" rx="3" fill="#2a2e31"/>'
    return s


def monitor_back(x, y, w, h):
    s = f'<rect x="{n(x-5)}" y="{n(y-5)}" width="{n(w+10)}" height="{n(h+10)}" rx="5" fill="url(#tm-dark)" stroke="#000" stroke-width="1.5"/>'
    s += f'<path d="M{n(x+14)} {n(y+10)}h{n(w-28)}M{n(x+14)} {n(y+16)}h{n(w-28)}" stroke="#0007" stroke-width="2"/>'
    s += f'<rect x="{n(x+w/2-7)}" y="{n(y+h+5)}" width="14" height="22" fill="#25292c"/><rect x="{n(x+w/2-28)}" y="{n(y+h+25)}" width="56" height="6" rx="3" fill="#2a2e31"/>'
    return s


def sticky(x, y, col="#f2d35e", rot=-4, w=24):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{w}" height="{w}" fill="{col}" transform="rotate({rot} {n(x+w/2)} {n(y+w/2)})"/><path d="M{n(x+4)} {n(y+8)}h{n(w-9)}M{n(x+4)} {n(y+14)}h{n(w-14)}" stroke="#7a5d10" stroke-width="1.2" transform="rotate({rot} {n(x+w/2)} {n(y+w/2)})"/>'


# ------------------------------------------------------------------ furniture
def desk_slab(x, y, w, h=16):
    return (f'<path d="M{n(x)} {n(y)}h{n(w)}l-10 -9h{n(-w+20)}z" fill="url(#tw-top)"/><rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#5a3a22"/>'
            f'<path d="M{n(x)} {n(y)}h{n(w)}" stroke="{RIM}" stroke-width="1.6" opacity=".55"/>')


def desk_front(x, y, w, h, drawers=2):
    s = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="url(#tw-wood)" stroke="#1e1209" stroke-width="2"/>'
    for i in range(drawers):
        dx = x + 10 + i * (w - 20) / drawers
        s += f'<rect x="{n(dx)}" y="{n(y+10)}" width="{n((w-20)/drawers-8)}" height="{n(h-24)}" fill="#00000022" stroke="#1e1209" stroke-width="1.5"/><rect x="{n(dx+(w-20)/drawers/2-14)}" y="{n(y+h/2-2)}" width="20" height="4" rx="2" fill="#c9a85a"/>'
    return s


def cabinet(x, y, w, h, drawers=4):
    s = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="url(#tm-metal)" stroke="#262a2c" stroke-width="2"/>'
    dh = h / drawers
    for i in range(drawers):
        s += f'<rect x="{n(x+5)}" y="{n(y+4+i*dh)}" width="{n(w-10)}" height="{n(dh-8)}" fill="none" stroke="#3a4044" stroke-width="1.4"/><rect x="{n(x+w/2-12)}" y="{n(y+dh*i+dh/2-3)}" width="24" height="5" rx="2" fill="#3a4044"/>'
        s += f'<rect x="{n(x+w/2-9)}" y="{n(y+dh*i+8)}" width="18" height="9" fill="#efe6d0"/>'
    return s


def plant(x, y):
    s = f'<path d="M{n(x-22)} {n(y-44)}h44l-6 44h-32z" fill="#7a3d2c"/><path d="M{n(x-22)} {n(y-44)}h44" stroke="{RIM}" opacity=".5" stroke-width="2"/>'
    for a, ln in [(-60, 80), (-35, 100), (-10, 110), (14, 104), (38, 92), (62, 76), (-80, 52), (80, 50)]:
        r_ = math.radians(a)
        ex, ey = x + math.sin(r_) * ln, y - 44 - math.cos(r_) * ln
        s += f'<path d="M{n(x)} {n(y-44)}Q{n(x+math.sin(r_)*ln*.2)} {n(y-44-math.cos(r_)*ln*.7)} {n(ex)} {n(ey)}Q{n(x+math.sin(r_)*ln*.7+10)} {n(y-44-math.cos(r_)*ln*.4)} {n(x)} {n(y-44)}Z" fill="#2f5a3a" stroke="#102414" stroke-width="1.5"/>'
    return s


def chair_back(cx, y, w=86, h=100):
    return f'<path d="M{n(cx-w/2)} {n(y+h)}L{n(cx-w/2+4)} {n(y+14)}Q{n(cx-w/2+4)} {n(y)} {n(cx-w/2+18)} {n(y)}L{n(cx+w/2-18)} {n(y)}Q{n(cx+w/2-4)} {n(y)} {n(cx+w/2-4)} {n(y+14)}L{n(cx+w/2)} {n(y+h)}Z" fill="#1c1a1e" stroke="#000" stroke-width="2"/>'


def floor_shadow(cx, y, rx, ry=10):
    return f'<ellipse cx="{n(cx)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="url(#tl-shadow)"/>'


def svg(w, h, inner, extra=""):
    return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false" {extra}>{inner}</svg>'
