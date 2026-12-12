"""Generators for the SVG exhibits and ledger/kit/palace markup. Everything is seeded, so builds are reproducible."""
import base64
import math
import os
import random
import struct

import content
from content import esc

# ------------------------------------------------------------------ icons (64 box)
ICON = {
    "nib": '<path d="M32 5 L45 30 C45 39 39 45 32 50 C25 45 19 39 19 30 Z"/><path d="M32 26 V50"/><circle cx="32" cy="23" r="3.2"/><path d="M23 57 H41"/>',
    "square": '<path d="M10 56 V10 L56 56 Z"/><path d="M20 56 V42 L34 56"/><path d="M10 22 H16 M10 34 H16 M10 46 H16"/>',
    "lens": '<circle cx="27" cy="27" r="17"/><path d="M40 40 L57 57" stroke-width="5"/><path d="M19 22 A10 10 0 0 1 26 17"/>',
    "compass": '<circle cx="32" cy="32" r="25"/><path d="M32 12 L38.5 32 L32 52 L25.5 32 Z"/><circle cx="32" cy="32" r="2.4"/><path d="M32 4 V9 M32 55 V60 M4 32 H9 M55 32 H60"/>',
    "book": '<rect x="8" y="42" width="48" height="10" rx="1"/><rect x="12" y="30" width="40" height="10" rx="1"/><rect x="6" y="18" width="42" height="10" rx="1" transform="rotate(-6 27 23)"/>',
    "reel": '<circle cx="32" cy="32" r="25"/><circle cx="32" cy="32" r="4"/><circle cx="32" cy="16" r="4.5"/><circle cx="32" cy="48" r="4.5"/><circle cx="16" cy="32" r="4.5"/><circle cx="48" cy="32" r="4.5"/>',
    "gear": '<circle cx="32" cy="32" r="13"/><circle cx="32" cy="32" r="5"/><path d="M32 6 V17 M32 47 V58 M6 32 H17 M47 32 H58 M14 14 L22 22 M42 42 L50 50 M50 14 L42 22 M22 42 L14 50"/>',
    "watch": '<circle cx="32" cy="37" r="22"/><path d="M25 8 H39 M32 8 V15"/><path d="M32 37 V23 M32 37 L42 43"/>',
    "flask": '<path d="M24 8 H40 M27 8 V26 L10 54 Q8 58 13 58 H51 Q56 58 54 54 L37 26 V8"/><path d="M17 44 H47"/>',
    "tree": '<circle cx="32" cy="12" r="5"/><circle cx="18" cy="34" r="5"/><circle cx="46" cy="34" r="5"/><circle cx="10" cy="54" r="4"/><circle cx="26" cy="54" r="4"/><circle cx="38" cy="54" r="4"/><circle cx="54" cy="54" r="4"/><path d="M29 16 L21 30 M35 16 L43 30 M15 38 L11 50 M21 38 L25 50 M43 38 L39 50 M49 38 L53 50"/>',
    "folder": '<path d="M6 14 H26 L32 21 H58 V52 H6 Z"/><path d="M6 26 H58"/>',
    "scene": '<circle cx="32" cy="32" r="24"/><path d="M8 32 H56 M32 8 C20 20 20 44 32 56 M32 8 C44 20 44 44 32 56"/>',
    "mail": '<rect x="6" y="14" width="52" height="36" rx="3"/><path d="M8 18 L32 36 L56 18"/>',
    "git": '<circle cx="18" cy="14" r="6"/><circle cx="18" cy="50" r="6"/><circle cx="46" cy="26" r="6"/><path d="M18 20 V44 M46 32 C46 42 30 38 20 45"/>',
    "in": '<rect x="8" y="8" width="48" height="48" rx="4"/><path d="M20 28 V44 M20 20 V21 M30 44 V28 M30 34 C30 26 44 26 44 34 V44"/>',
    "x": '<svg viewBox="0 0 24 24" x="12" y="12" width="40" height="40"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z" style="fill:currentColor" stroke="none"/></svg>',
    "ig": '<rect x="8" y="8" width="48" height="48" rx="14"/><circle cx="32" cy="32" r="11"/><path d="M45 19 V19.5"/>',
    "doc": '<path d="M14 6 H38 L50 18 V58 H14 Z"/><path d="M38 6 V18 H50"/><path d="M22 30 H42 M22 38 H42 M22 46 H34"/>',
    "brain": '<path d="M32 10 C22 6 12 14 14 24 C8 28 10 40 18 42 C20 52 32 54 32 54 C32 54 44 52 46 42 C54 40 56 28 50 24 C52 14 42 6 32 10 Z"/><path d="M32 12 V52"/>',
}


def svgicon(name, cls="", w=2.2):
    return (f'<svg class="{cls}" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="{w*64/40:.2f}" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{ICON[name]}</svg>')


# ------------------------------------------------------------------ fingerprint
def fingerprint():
    rnd = random.Random(7)
    paths = []
    cx, cy = 60, 88
    for i in range(1, 9):
        rx = 3.2 + i * 5.2
        ry = rx * 1.26
        a0 = 188 + rnd.uniform(-8, 10) + i * 1.2
        a1 = 352 + rnd.uniform(-10, 6) - i * 1.2
        pts = []
        for j in range(23):
            th = math.radians(a0 + (a1 - a0) * j / 22)
            wob = 1 + 0.025 * math.sin(j * 1.7 + i)
            pts.append((cx + rx * wob * math.cos(th), cy + ry * wob * math.sin(th)))
        paths.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts))
    for i in range(3):
        rx, ry = 16 + i * 8.5, 12 + i * 4.5
        th0, th1 = math.radians(24 + i * 4), math.radians(156 - i * 4)
        pts = [(cx + rx * math.cos(th0 + (th1 - th0) * j / 16), cy + 7 + ry * math.sin(th0 + (th1 - th0) * j / 16)) for j in range(17)]
        paths.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts))
    paths.append(f"M{cx} {cy-7} a3 4.2 0 1 0 .1 0")
    body = "".join(f'<path class="ridge" pathLength="1" style="--i:{i}" d="{d}"/>' for i, d in enumerate(paths))
    return ('<svg viewBox="0 0 120 150" role="img" aria-label="A stylised fingerprint, drawn as concentric ridges.">'
            f'<g fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" opacity=".88">{body}</g></svg>')


def brand_favicon(initials):
    """Browser tab icon: data URI for images/logo.png (or logo.jpg) when present, or the initials SVG seal."""
    img_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
    img_path = next((os.path.join(img_dir, n) for n in ("logo.png", "logo.jpg", "logo.jpeg") if os.path.isfile(os.path.join(img_dir, n))), None)
    if img_path:
        mime, _, _ = image_info(img_path)
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        return f"data:{mime};base64,{b64}"
    return (f"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230F0A08'/%3E"
            f"%3Ccircle cx='16' cy='16' r='12.5' fill='none' stroke='%23C9A85A' stroke-width='1.6'/%3E"
            f"%3Ctext x='16' y='20.8' text-anchor='middle' font-family='Georgia,serif' font-style='italic' font-size='12.5' fill='%23C9A85A'%3E{initials}%3C/text%3E%3C/svg%3E")


def print_back():
    """The other side of the print card: uses images/print-back.jpg when present, or the original faceless SVG fallback."""
    img_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", "print-back.jpg")
    if os.path.isfile(img_path):
        mime, w, h = image_info(img_path)
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        size = f' width="{w}" height="{h}"' if w and h else ""
        return f'<img src="data:{mime};base64,{b64}" alt="Evidence photograph on the back of the print card."{size} loading="lazy" decoding="async">'
    return (
        '<svg viewBox="0 0 120 150" role="img" aria-label="An evidence photograph of a faceless figure in a three-piece suit, a red pen smile drawn over the head.">'
        '<defs><linearGradient id="pb-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--pb-bg1)"/><stop offset="1" stop-color="var(--pb-bg2)"/></linearGradient>'
        '<radialGradient id="pb-vg" cx=".5" cy=".42" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".42"/></radialGradient></defs>'
        '<rect width="120" height="150" fill="url(#pb-bg)"/>'
        '<path d="M6 150L12 124Q18 108 44 101L60 112L76 101Q102 108 108 124L114 150Z" fill="var(--pb-suit)"/>'
        '<path d="M45 111L60 136L75 111L78 150H42Z" fill="var(--pb-vest)"/>'
        '<path d="M46 100L60 109L74 100L75 111L60 136L45 111Z" fill="var(--pb-shirt)"/>'
        '<path d="M57 109H63L65 133L60 141L55 133Z" fill="var(--pb-tie)"/>'
        '<path d="M44 101L34 128L50 140M76 101L86 128L70 140" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="1.4" stroke-linejoin="round"/>'
        '<circle cx="60" cy="144" r="1.4" fill="var(--pb-shirt)" opacity=".7"/><circle cx="60" cy="149" r="1.4" fill="var(--pb-shirt)" opacity=".7"/>'
        '<path d="M52 82H68L69 104L60 110L51 104Z" fill="var(--pb-skin)"/><path d="M52 90Q60 96 68 90V84H52Z" fill="#000" opacity=".16"/>'
        '<ellipse cx="60" cy="58" rx="22" ry="27" fill="var(--pb-skin)"/>'
        '<path d="M37 54Q36 28 60 26Q84 28 83 54Q78 40 60 40Q42 40 37 54Z" fill="var(--pb-hair)"/>'
        '<rect width="120" height="150" fill="url(#pb-vg)"/>'
        '<g fill="none" stroke="var(--pb-mark)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" opacity=".92">'
        '<path d="M64 27C86 28 92 49 88 63C84 81 66 90 51 86C34 82 28 62 33 47C38 33 52 26 68 30"/>'
        '<path d="M46 67Q60 82 75 66"/></g>'
        '<g fill="var(--pb-mark)" opacity=".92"><circle cx="49.5" cy="50" r="3.1"/><circle cx="71" cy="49.5" r="3.1"/></g>'
        '</svg>')


# ------------------------------------------------------------------ case 001
def forge():
    chips = [("Codeforces", "cf", 74), ("LeetCode", "lc", 165), ("GeeksforGeeks", "gf", 256)]
    th = ch = ""
    for i, (n, k, y) in enumerate(chips):
        th += f'<path class="th rd" data-s="{k}" pathLength="1" style="--i:{i}" stroke-width="2.4" stroke-linecap="round" d="M180 {y} C 254 {y}, 258 165, 330 165"/>'
        ch += (f'<g class="chip" data-s="{k}"><rect x="22" y="{y-19}" width="158" height="38" rx="3"/>'
               f'<text x="101" y="{y+5.5}" text-anchor="middle" font-size="15.5" class="ink">{n}</text></g>')
    rows = ""
    for i, w in enumerate((92, 118, 74)):
        y = 214 + i * 24
        fillattr = 'fill="currentColor"' if i == 0 else ""
        rows += (f'<circle cx="354" cy="{y}" r="5" class="ln" stroke-width="1.4" {fillattr}/>'
                 f'<path d="M370 {y} h{w}" class="ln2" stroke-width="2" stroke-linecap="round" opacity=".6"/>')
    return ('<svg class="ex ex-forge" viewBox="0 0 520 352" role="img" aria-label="Schematic. Problems from Codeforces, LeetCode and GeeksforGeeks run into one list of 10K+ problems, with a friends-only filter and a tally of 100+ users.">'
            f'{ch}{th}'
            '<rect x="330" y="58" width="172" height="214" rx="5" fill="var(--paper)" class="ln" stroke-width="1.6"/>'
            '<path d="M346 84 h110 M346 96 h86" class="ln2" stroke-width="2.6" stroke-linecap="round" opacity=".5"/>'
            '<g class="g-prob"><text x="416" y="156" text-anchor="middle" font-size="58" class="disp ink" data-count="10" data-suffix="K+">10K+</text>'
            '<text x="416" y="182" text-anchor="middle" font-size="16" class="ink2">problems</text></g>'
            '<g class="g-users"><text x="416" y="156" text-anchor="middle" font-size="58" class="disp ink">100+</text>'
            '<text x="416" y="182" text-anchor="middle" font-size="16" class="ink2">unique users</text>'
            '<text x="416" y="204" text-anchor="middle" font-size="16" class="ink2">280+ sessions</text></g>'
            f'<g class="rows">{rows}</g>'
            '<g class="fswitch"><rect x="330" y="296" width="172" height="36" rx="18" class="ln" stroke-width="1.4"/>'
            '<text x="350" y="319" font-size="14.5" class="ink2">friends only</text>'
            '<rect class="sw" x="452" y="303" width="40" height="22" rx="11"/><circle class="kn" cx="463" cy="314" r="8"/></g>'
            + "".join(f'<circle cx="180" cy="{y}" r="4.4" fill="var(--red)"/>' for _, _, y in chips) +
            '<circle cx="330" cy="165" r="4.8" fill="var(--red)"/>'
            '</svg>')


# ------------------------------------------------------------------ case 002
PX, PY, PW, PH = 58, 18, 440, 236


def _axes(xl, yl):
    return (f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" class="ln" stroke-width="1.5"/>'
            f'<text x="{PX+PW/2}" y="{PY+PH+28}" text-anchor="middle" font-size="12.5" class="ink2">{xl}</text>'
            f'<text x="20" y="{PY+PH/2}" text-anchor="middle" font-size="12.5" class="ink2" transform="rotate(-90 20 {PY+PH/2})">{yl}</text>')


def bcg():
    quads = [("stars", "Stars", PX, PY, "high growth, high share. Back them to stay on top."),
             ("qm", "Question marks", PX + PW / 2, PY, "high growth, low share. Decide whether to push or drop."),
             ("cows", "Cash cows", PX, PY + PH / 2, "low growth, high share. They fund everything else."),
             ("dogs", "Dogs", PX + PW / 2, PY + PH / 2, "low growth, low share. Review, rework or retire.")]
    q = ""
    for k, name, x, y, desc in quads:
        right = k in ("qm", "dogs")
        lx = x + PW / 2 - 12 if right else x + 12
        ly = y + 26 if k in ("stars", "qm") else y + PH / 2 - 12
        q += (f'<g class="q" tabindex="0" role="button" data-t="{name}: {desc}" aria-label="{name}: {desc}">'
              f'<rect x="{x}" y="{y}" width="{PW/2}" height="{PH/2}"/>'
              f'<text x="{lx}" y="{ly}" text-anchor="{"end" if right else "start"}" font-size="17" class="itl ink">{name}</text></g>')
    dots = [(.26, .34), (.38, .42), (.17, .41), (.62, .31), (.77, .39), (.70, .45), (.90, .33), (.14, .58), (.34, .63),
            (.25, .72), (.62, .60), (.80, .57), (.71, .73), (.90, .65), (.57, .77), (.43, .24), (.30, .84)]
    d = ""
    for i, (u, v) in enumerate(dots):
        d += f'<circle class="dot" cx="{PX+u*PW:.1f}" cy="{PY+v*PH:.1f}" r="{4.6 if i % 5 else 6}" fill="{"var(--gold)" if i in (0,5,9) else "var(--burg)"}" opacity=".9" pointer-events="none"/>'
    return ('<svg class="ex" viewBox="0 0 520 300" role="group" aria-label="Schematic BCG matrix. Menu items plotted by market growth and relative share, in four quadrants.">'
            f'{_axes("relative market share", "market growth")}'
            f'<path d="M{PX+PW/2} {PY} v{PH} M{PX} {PY+PH/2} h{PW}" class="ln2" stroke-width="1" stroke-dasharray="4 4" opacity=".7"/>'
            f'{d}{q}</svg>')


def rfm():
    rnd = random.Random(11)
    segs = [("Champions", .19, .24, 11, 6.2, "var(--burg)", "ordered recently, order often, spend the most."),
            ("Loyal", .50, .27, 9, 5.2, "var(--gold)", "order often, a little less recently."),
            ("At risk", .82, .27, 8, 4.8, "var(--red)", "used to order often, not lately. Worth a nudge."),
            ("New", .17, .76, 9, 3.8, "var(--ink2)", "ordered recently, only a few times so far."),
            ("Lost", .83, .77, 9, 3.8, "var(--rule)", "ordered rarely, and not for a long time.")]
    out = ""
    for name, u, v, n, r, col, desc in segs:
        cx, cy = PX + u * PW, PY + v * PH
        dots = "".join(f'<circle class="dot" cx="{cx + rnd.gauss(0, 24):.1f}" cy="{cy + rnd.gauss(0, 17):.1f}" r="{r * rnd.uniform(.7, 1.3):.1f}" fill="{col}" opacity=".82"/>' for _ in range(n))
        out += (f'<g class="q" tabindex="0" role="button" data-t="{name}: {desc}" aria-label="{name}: {desc}">'
                f'<rect x="{cx-70:.1f}" y="{cy-52:.1f}" width="140" height="104" rx="6"/>{dots}'
                f'<text x="{cx:.1f}" y="{cy+(66 if v > .5 else -60):.1f}" text-anchor="middle" font-size="16" class="itl ink">{name}</text></g>')
    return ('<svg class="ex" viewBox="0 0 520 300" role="group" aria-label="Schematic RFM segmentation. Customers grouped by how recently and how often they order, in five segments.">'
            f'{_axes("recency: recent to long ago", "frequency: often (top)")}{out}</svg>')


def forecast():
    rnd = random.Random(5)
    n_h, n_f = 62, 24
    tot = n_h + n_f
    X = lambda i: PX + 14 + (PW - 28) * i / (tot - 1)
    Y = lambda v: PY + PH - 22 - v * (PH - 54)
    hist = [.30 + .0042 * i + .085 * math.sin(i * 2 * math.pi / 7) + rnd.uniform(-.025, .025) for i in range(n_h)]
    fut = [.30 + .0042 * (n_h + j) + .075 * math.sin((n_h + j) * 2 * math.pi / 7) for j in range(n_f)]
    h_pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(hist))
    f_pts = " ".join(f"{X(n_h-1+j):.1f},{Y(v):.1f}" for j, v in enumerate([hist[-1]] + fut))
    up = [(X(n_h + j), Y(v + .02 + .004 * j)) for j, v in enumerate(fut)]
    dn = [(X(n_h + j), Y(v - .02 - .004 * j)) for j, v in enumerate(fut)]
    band = " ".join(f"{x:.1f},{y:.1f}" for x, y in up + dn[::-1])
    grid = "".join(f'<path d="M{PX} {PY+PH*k/5:.1f} h{PW}" class="ln2" stroke-width=".6" opacity=".4"/>' for k in range(1, 5))
    tx = X(n_h - 1)
    return ('<svg class="ex" viewBox="0 0 520 300" role="img" aria-label="Schematic demand forecast. A weekly demand history, then a dashed machine-learning forecast with a shaded range.">'
            f'{_axes("time", "demand")}{grid}'
            f'<polygon points="{band}" fill="var(--burg)" opacity=".16"/>'
            f'<polyline points="{h_pts}" fill="none" class="ln" stroke-width="1.7" stroke-linejoin="round"/>'
            f'<polyline points="{f_pts}" fill="none" stroke="var(--burg)" stroke-width="2.2" stroke-dasharray="6 5" stroke-linejoin="round"/>'
            f'<path d="M{tx:.1f} {PY+8} V{PY+PH}" class="rd" stroke-width="1.2" stroke-dasharray="3 4"/>'
            f'<text x="{tx-8:.1f}" y="{PY+26}" text-anchor="end" font-size="23" class="hd bg">history</text>'
            f'<text x="{tx+10:.1f}" y="{PY+26}" font-size="23" class="hd bg">forecast</text></svg>')


# ------------------------------------------------------------------ case 003
def crash():
    rnd = random.Random(3)
    n, spike = 140, 84
    x0, x1, mid, amp = 24, 496, 100, 66
    pts = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        if i < spike - 1:
            y = mid + math.sin(i * 1.9) * 3.4 + math.sin(i * .63) * 3 + rnd.uniform(-1.5, 1.5)
        elif i == spike - 1:
            y = mid - amp * .35
        elif i == spike:
            y = mid - amp
        elif i == spike + 1:
            y = mid + amp * .62
        elif i == spike + 2:
            y = mid - amp * .3
        else:
            k = i - spike - 2
            y = mid + math.sin(i * 2.1) * (14 * math.exp(-k / 7)) + rnd.uniform(-1, 1)
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    sx, sy = pts[spike]
    thr = mid - amp * .55
    route = "M34 274 C 92 232, 142 298, 204 258 S 300 220, 352 266"
    rings = "".join(f'<circle class="ring" cx="352" cy="266" r="{r}" fill="none" stroke="var(--red)" stroke-width="1.5" opacity="{o}"/>' for r, o in ((12, .7), (22, .45), (32, .25)))
    return (f'<svg class="ex ex-crash" viewBox="0 0 520 330" data-fs="{spike/(n-1):.4f}" role="img" '
            'aria-label="Schematic. A motion-sensor trace runs flat, then spikes past a threshold at the moment of impact. An SOS alert goes out from the point on the route where it happened.">'
            f'<text x="24" y="22" font-size="13" class="ink2">motion sensor</text>'
            f'<path d="M{x0} {thr:.1f} H{x1}" class="rd" stroke-width="1.2" stroke-dasharray="5 4"/>'
            f'<text x="{x1}" y="{thr-6:.1f}" text-anchor="end" font-size="12" fill="var(--red)">threshold</text>'
            f'<path class="trace ln" pathLength="1" stroke-width="1.7" stroke-linejoin="round" d="{d}"/>'
            f'<circle class="hit" cx="{sx:.1f}" cy="{sy:.1f}" r="5.5" fill="none" stroke="var(--red)" stroke-width="2"/>'
            f'<text class="hit hd" x="{sx+14:.1f}" y="{sy+6:.1f}" font-size="26" fill="var(--burg)" transform="rotate(-4 {sx+14:.1f} {sy+6:.1f})">impact</text>'
            '<g class="streets" fill="none" stroke="var(--ink2)" stroke-width="1" opacity="0"><path d="M24 226H496M24 262H496M24 298H496M92 214V318M204 214V318M300 214V318M410 214V318" opacity=".35"/>'
            '<path class="mpin" d="M352 260C352 260 337 246 337 236A15 15 0 0 1 367 236C367 246 352 260 352 260Z" fill="var(--red)" stroke="none" opacity="1"/><circle cx="352" cy="236" r="5" fill="var(--paper)" stroke="none"/></g>'
            '<text x="24" y="206" font-size="13" class="ink2">GPS route</text>'
            f'<path id="route" d="{route}" fill="none" class="ln2" stroke-width="1.6" stroke-dasharray="2 5" stroke-linecap="round"/>'
            f'<g class="sos">{rings}<circle cx="352" cy="266" r="6" fill="var(--red)"/><text x="394" y="271" font-size="15" class="ink">SOS</text></g>'
            '<circle class="rider" cx="34" cy="274" r="6.5" fill="var(--ink)"/>'
            '</svg>')


# ------------------------------------------------------------------ generic exhibit: a taped print of your own screenshot
def image_info(path):
    """(mime, width, height) for a PNG, JPEG, WebP or GIF, read from the file header. Raises ValueError for anything else."""
    with open(path, "rb") as f:
        d = f.read(65536)
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", d[16:24])
        return "image/png", w, h
    if d[:6] in (b"GIF87a", b"GIF89a"):
        w, h = struct.unpack("<HH", d[6:10])
        return "image/gif", w, h
    if d[:4] == b"RIFF" and d[8:12] == b"WEBP":
        kind = d[12:16]
        if kind == b"VP8X":
            return "image/webp", 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", d[26:30])
            return "image/webp", w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            b = int.from_bytes(d[21:25], "little")
            return "image/webp", (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    if d[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(d):
            if d[i] != 0xFF:
                i += 1
                continue
            m = d[i + 1]
            if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", d[i + 5:i + 9])
                return "image/jpeg", w, h
            i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
        return "image/jpeg", 0, 0
    raise ValueError(f"{os.path.basename(path)} is not a PNG, JPEG, WebP or GIF image")


def card_exhibit(n, case):
    """The exhibit for a project that has no hand-drawn art: its own screenshot as a taped print, or a sealed evidence sheet if there is none."""
    fid = f"ex-card-{n}"
    title = case["title"]
    if case.get("image"):
        path = os.path.join(content.base_dir(), case["image"])
        mime, w, h = image_info(path)
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        size = f' width="{w}" height="{h}"' if w and h else ""
        body = f'<div class="print"><img src="data:{mime};base64,{b64}" alt="{esc(case.get("imageAlt", ""))}"{size} loading="lazy" decoding="async"></div>'
    else:
        bars = "".join(f'<rect x="34" y="{86 + i * 26}" width="{w}" height="12" fill="currentColor" opacity="{o}"/>'
                       for i, (w, o) in enumerate([(300, .85), (250, .85), (322, .85), (190, .85), (276, .85)]))
        body = ('<div class="print print--blank"><svg class="ex" viewBox="0 0 400 250" role="img" aria-label="A sealed evidence sheet with its contents blacked out.">'
                f'<text x="34" y="48" font-size="15" class="ink2" letter-spacing="1.5">EXHIBIT {n}</text><path d="M34 60H366" stroke="currentColor" stroke-width="1" opacity=".5"/>'
                f'<g class="ink">{bars}</g>'
                '<g transform="rotate(-9 290 205)" fill="none" stroke="var(--red)" stroke-width="2.4" opacity=".85"><rect x="222" y="184" width="136" height="40" rx="3"/>'
                '<text x="290" y="212" text-anchor="middle" font-size="19" fill="var(--red)" stroke="none" letter-spacing="3">SEALED</text></g></svg></div>')
    cap = case.get("caption")
    return (f'<figure class="exhibit exhibit--card" id="{fid}"><i class="pin" aria-hidden="true"></i>{body}'
            + (f'<figcaption>{esc(cap)}</figcaption>' if cap else "") + '</figure>')


# ------------------------------------------------------------------ ledger
def _gauge(bands, lo, hi, ticks, cur, val, label):
    span = hi - lo
    short = {"Specialist": "Spec."}
    b = "".join(f'<span style="flex:{t-f}" class="{"on" if n == cur else ""}"' + (f' data-short="{short[n]}"' if n in short else "") + f'>{n}</span>'
                for f, t, n in bands)
    t = "".join(f'<span style="left:{(v-lo)/span*100:.2f}%">{v}</span>' for v in ticks)
    p = (val - lo) / span * 100
    return (f'<div class="gauge" role="img" aria-label="{label}"><div class="bands">{b}</div><div class="ticks">{t}</div>'
            f'<i class="marker" data-p="{p:.2f}%" style="--p:{p:.2f}%"></i></div>')


CF_BANDS = [(0, 1200, "Newbie"), (1200, 1400, "Pupil"), (1400, 1600, "Specialist"), (1600, 1900, "Expert"), (1900, 2100, "Candidate Master"),
            (2100, 2300, "Master"), (2300, 2400, "International Master"), (2400, 3000, "Grandmaster"), (3000, 4000, "Legendary Grandmaster")]
CC_BANDS = [(0, 1400, "1-star"), (1400, 1600, "2-star"), (1600, 1800, "3-star"), (1800, 2000, "4-star"), (2000, 2200, "5-star"),
            (2200, 2500, "6-star"), (2500, 3000, "7-star")]


def _band(bands, rating):
    for i, (f, t, _) in enumerate(bands):
        if f <= rating < t:
            return i
    return len(bands) - 1


def cf_rank(rating):
    """The Codeforces title for a rating, lower case, as the stats file spells it."""
    return CF_BANDS[_band(CF_BANDS, rating)][2].lower()


def ledger():
    rows = []
    P = content.get()["ledger"]

    def big(letter, num, label, viz, count=None, live=""):
        dc = f' data-count="{count}"' if count is not None else ""
        lv = f' data-live="{live}"' if live else ""
        # observed / deduced notes are filled in by the sync script, and stay hidden until real data arrives
        notes = '<div class="live"><p class="obs typed" data-obs hidden></p><p class="ded hand" data-ded hidden></p></div>' if live else ""
        return (f'<li class="ev"{lv}><i class="pin pin--flat"></i><span class="id typed">{letter}</span>'
                f'<div class="main"><p class="num"{dc}>{num}</p><p class="lbl">{esc(label)}</p></div><div class="viz">{viz}{notes}</div></li>')

    def simple(letter, num, label, note, viz=""):
        np_ = content.number_parts(num)
        dc = ""
        if np_:
            cnt, pre, suf = np_
            dc = f' data-count="{cnt}"' + (f' data-prefix="{pre}"' if pre else "") + (f' data-suffix="{suf}"' if suf else "")
        return (f'<li class="ev ev--s"><i class="pin pin--flat"></i><span class="id typed">{letter}</span>'
                f'<p class="num"{dc}>{esc(num)}</p><div class="tx"><p class="lbl">{esc(label)}</p><p class="nt">{esc(note)}</p>{viz}</div></li>')

    for i, r in enumerate(P):
        letter = chr(65 + i)
        k = r["kind"]
        if k == "codeforces":
            v = r["rating"]
            ci = _band(CF_BANDS, v)
            lo_i, hi_i = max(0, ci - 1), min(len(CF_BANDS) - 1, ci + 2)
            lo = (min(800, v // 100 * 100) if lo_i == 0 else CF_BANDS[lo_i][0])
            bands = [(max(f, lo), t, n) for f, t, n in CF_BANDS[lo_i:hi_i + 1]]
            f, t, name = CF_BANDS[ci]
            viz = _gauge(bands, lo, bands[-1][1], [b[1] for b in bands], name, v,
                         f"Codeforces rating {v}, in the {name} band, which runs from {f} to {t - 1}.")
            rows.append(big(letter, v, r.get("label", "Codeforces rating"), viz, v, "cf"))
        elif k == "codechef":
            v = r["peak"]
            ci = _band(CC_BANDS, v)
            lo_i = max(0, min(ci - 1, len(CC_BANDS) - 5))
            win = CC_BANDS[lo_i:lo_i + 5]
            lo = 1000 if lo_i == 0 else win[0][0]
            bands = [(max(f, lo), t, n) for f, t, n in win]
            f, t, name = CC_BANDS[ci]
            viz = _gauge(bands, lo, bands[-1][1], [b[1] for b in bands], name, v,
                         f"CodeChef peak rating {v}, in the {name} band, which runs from {f} to {t - 1}.")
            rows.append(big(letter, v, r.get("label", "CodeChef peak rating"), viz, v))
        elif k == "leetcode":
            v, top = r["rating"], r["topPercent"]
            p = f"{100 - top:.2f}%"
            viz = (f'<div class="gauge" style="padding-top:42px" role="img" aria-label="LeetCode rating {v}, top {top:g} percent of rated participants.">'
                   f'<div class="pct" style="--p:{p}" data-p="{p}"><i></i><b></b><em>top {top:g} percent</em></div>'
                   '<div class="pctl"><span>0</span><span>percentile</span><span>100</span></div></div>')
            rows.append(big(letter, v, r.get("label", "LeetCode rating"), viz, v, "lc"))
        elif k == "rank":
            rk, of = r["rank"], r["of"]
            p = f"{rk / of * 100:.2f}%"
            viz = (f'<div class="rank" style="--p:{p}" data-p="{p}" role="img" aria-label="Rank {rk} on a scale from 1 to {of:,}."><i></i></div>'
                   f'<div class="pctl"><span>1</span><span>{of:,}</span></div>')
            rows.append(simple(letter, r["value"], r["label"], r["note"], viz))
        else:
            rows.append(simple(letter, r["value"], r["label"], r.get("note", "")))
    # every row gets an address (ev-1, ev-2, ...) so the slips on the board can lead to the row they are about
    rows = [r.replace('<li class="ev', f'<li id="ev-{i + 1}" class="ev', 1) for i, r in enumerate(rows)]
    return '<ol class="ledger paper">' + "".join(rows) + "</ol>"


# ------------------------------------------------------------------ toolkit
def kit():
    out = ""
    for g in content.get()["toolkit"]:
        li = "".join(f'<li data-c="{esc(c)}">{esc(n)}</li>' if c else f'<li>{esc(n)}</li>' for n, c in g["items"])
        extra = g.get("also")
        out += (f'<section class="bay{" bay--big" if g.get("big") else ""}">{svgicon(g["icon"])}<h3 class="plaque">{esc(g["title"])}</h3>'
                f'<ul>{li}</ul>{f"<p class=also>{esc(extra)}</p>" if extra else ""}</section>')
    return out


# ------------------------------------------------------------------ palace
# Which walls of each room have a wide door and which a narrow one: the floor plan is a fixed 2 x 3 grid, so this belongs to the slot.
DOORS = [("", "r"), ("r", "b"), ("r b", ""), ("r", "r b"), ("b", "r"), ("", "")]


def palace():
    out = ""
    for i, (room, (dw, dn)) in enumerate(zip(content.get()["palace"], DOORS)):
        ent = ('<i class="enter" aria-hidden="true"><svg viewBox="0 0 20 44" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="3 5"><path d="M10 42 V8"/>'
               '<path d="M3 15 L10 6 L17 15" stroke-dasharray="none"/></svg><span>entrance</span></i>') if i == 0 else ""
        out += (f'<li class="room" data-dw="{dw}" data-dn="{dn}">{ent}{svgicon(room["icon"], "gl")}<h3>{esc(room["name"])}</h3><p>{esc(room["note"])}</p><span class="n" aria-hidden="true">{i+1}</span></li>')
    return out


# ------------------------------------------------------------------ the teacup (sync button)
def cup():
    return ('<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<g class="steam"><path class="s1" pathLength="1" d="M24 23 C19 18 29 14 24 8"/><path class="s2" pathLength="1" d="M33 23 C28 18 38 14 33 7"/>'
            '<path class="s3" pathLength="1" d="M42 23 C37 18 47 14 42 9"/></g>'
            '<path d="M14 29 H49 V35 C49 45 42 51 31.5 51 C21 51 14 45 14 35 Z"/>'
            '<path d="M49 32 H52 C58 32 58 42 51 43 L47.5 43"/>'
            '<path d="M7 57 C20 60.5 43 60.5 56 57"/></svg>')


# ------------------------------------------------------------------ torn edge between the pinned wall and the desk
def tear():
    rnd = random.Random(11)
    pts, x, y = [], 0.0, 20.0
    while x < 100:
        pts.append(f"{x:.2f}% {y:.1f}px")
        x += rnd.uniform(0.35, 1.1)
        y = min(34.0, max(8.0, y + rnd.uniform(-9, 9) * (0.6 if rnd.random() < .7 else 1.6)))
    pts.append(f"100% {y:.1f}px")
    return "polygon(" + ",".join(pts) + ",100% 100%,0 100%)"