"""Places the bureau: clusters, walls, floor, board, door, and the HTML that holds them."""
import math
import re
import random

from tour_art import *  # noqa: F401,F403
from tour_art import n, svg, lit, RIM, JK, FLOOR_Y, CEIL_Y, Z_NEAR, Z_FAR, PERSP
import tour_art as A
import content
import metrics as M
from content import xesc


def at(inner, cx, base, s):
    return f'<g transform="translate({n(cx)} {n(base)}) scale({s}) translate({n(-cx)} {n(-base)})">{inner}</g>'


# ------------------------------------------------------------------ clusters (billboards: svg, w, h)
def cl_analyst():
    w, h = 430, 320
    s = A.floor_shadow(215, h - 6, 205)
    s += A.desk_front(30, 238, 370, 80) + A.desk_slab(30, 232, 370)
    s += A.monitor_front(250, 112, 140, 92, A.screen_code(250, 112, 140, 92, 4), glow=False)
    s += A.monitor_front(64, 88, 184, 120, A.screen_dash(64, 88, 184, 120))
    s += A.keyboard(150, 230, 90) + A.mug(392, 232, steam=True) + A.papers(70, 230, 56)
    s += A.bust(322, 254, "navy", "#1a120e", "short", "#7d5744", back=True, cls="an-breathe")
    s += A.chair_back(322, 196, 92, 130)
    return svg(w, h, s), w, h


def cl_phone():
    w, h = 420, 330
    s = A.floor_shadow(210, h - 6, 200)
    s += A.bust(262, 226, "burg", "#241810", "bob", "#9a6c52", cls="an-phone")
    cx, sh = 262, 226 - 96
    s += A.limb([(cx + 38, sh + 14), (cx + 64, sh + 54), (cx + 26, sh - 40)], JK["burg"][2], hand=8, skin="#9a6c52")
    s += f'<rect x="{cx+20}" y="{sh-66}" width="10" height="44" rx="5" fill="#15110f" transform="rotate(-10 {cx+25} {sh-44})"/>'
    s += A.limb([(cx - 38, sh + 14), (cx - 54, sh + 62), (cx - 20, sh + 100)], JK["burg"][2], hand=8, skin="#9a6c52")
    s += A.desk_front(40, 232, 340, 94) + A.desk_slab(40, 226, 340)
    s += A.monitor_back(62, 112, 132, 84)
    s += A.sticky(76, 122, "#f2d35e", -5) + A.sticky(108, 130, "#f19ab0", 4) + A.sticky(150, 122, "#9ad0f1", -3)
    s += A.deskphone(318, 226, rings=True) + A.mug(372, 226, steam=True) + A.papers(210, 226, 60)
    return svg(w, h, s), w, h


def cl_table():
    w, h = 540, 372
    s = A.floor_shadow(270, h - 8, 250)
    s += at(A.stand(170, 356, "olive", "#4a3322", "short", "#c99a7a", "#1b1a1e", pose="point", cls="an-breathe", tie="#8a2a2a"), 170, 356, .96)
    s += at(A.stand(372, 356, "char", "#14100d", "short", "#9a6c52", "#23201f", pose="hold", cls="an-breathe",
                    prop='<rect x="352" y="196" width="40" height="52" fill="#d9c79a" stroke="#0007" transform="rotate(-6 372 222)"/>'), 372, 356, .9)
    s += A.desk_front(50, 262, 440, 100, drawers=3) + A.desk_slab(50, 252, 440)
    s += A.papers(110, 250, 90, -6, 4) + A.papers(260, 250, 80, 5, 3) + A.papers(390, 250, 64, -3, 2)
    s += A.lamp(430, 252, flip=True) + A.mug(98, 250)
    return svg(w, h, s), w, h


def cl_tech():
    w, h = 480, 330
    s = A.floor_shadow(240, h - 6, 220)
    s += A.desk_front(30, 238, 420, 80) + A.desk_slab(30, 232, 420)
    s += A.monitor_front(172, 100, 130, 100, A.screen_commits(172, 100, 130, 100), glow=True)
    s += A.monitor_front(322, 104, 122, 96, A.screen_rank(322, 104, 122, 96), glow=True)
    s += A.keyboard(190, 230, 100) + A.mug(60, 232) + A.sticky(146, 120, "#f2d35e", 3)
    s += A.bust(100, 262, "char", "#8a3a22", "long", "#c99a7a", back=True, cls="an-breathe")
    s += A.chair_back(100, 204, 96, 126)
    return svg(w, h, s), w, h


def cl_reader():
    w, h = 440, 350
    s = A.floor_shadow(220, h - 6, 200)
    s += A.cabinet(318, 112, 100, 230, 4)
    s += A.bust(150, 246, "mustard", "#24180f", "curly", "#5e4033", cls="an-lean", glasses=True)
    cx, sh = 150, 246 - 96
    s += A.limb([(cx - 38, sh + 14), (cx - 52, sh + 64), (cx - 14, sh + 86)], JK["mustard"][2], hand=8, skin="#5e4033")
    s += A.limb([(cx + 38, sh + 14), (cx + 52, sh + 64), (cx + 14, sh + 86)], JK["mustard"][2], hand=8, skin="#5e4033")
    s += '<g class="an-read"><rect x="112" y="156" width="78" height="54" fill="#d9c79a" stroke="#0008" stroke-width="1.5" transform="rotate(-4 150 183)"/><path d="M124 170h50M124 180h40M124 190h46" stroke="#6a5a30" stroke-width="2" transform="rotate(-4 150 183)"/></g>'
    s += A.desk_front(20, 248, 284, 94) + A.desk_slab(20, 242, 284)
    s += A.mug(266, 242, steam=True)
    return svg(w, h, s), w, h


def cl_rolling():
    w, h = 400, 400
    s = A.floor_shadow(200, h - 8, 180)
    bx, by, bw, bh = 150, 34, 230, 216
    s += f'<path d="M{bx+30} {by+bh}V{h-14}M{bx+bw-30} {by+bh}V{h-14}M{bx+20} {h-14}H{bx+bw-20}" stroke="#7d868b" stroke-width="7" stroke-linecap="round" fill="none"/>'
    s += f'<circle cx="{bx+30}" cy="{h-8}" r="7" fill="#1c1c1c"/><circle cx="{bx+bw-30}" cy="{h-8}" r="7" fill="#1c1c1c"/>'
    s += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" fill="url(#tm-metal)" stroke="#262a2c" stroke-width="2"/><rect x="{bx+8}" y="{by+8}" width="{bw-16}" height="{bh-16}" fill="url(#tb-board)"/>'
    rnd = random.Random(21)
    for i, (px, py) in enumerate([(166, 54), (232, 50), (298, 60), (170, 130), (300, 150), (240, 176)]):
        s += f'<g transform="rotate({rnd.randint(-6,6)} {px+24} {py+24})"><rect x="{px}" y="{py}" width="48" height="52" fill="#fffaf0" stroke="#0004"/><rect x="{px+5}" y="{py+5}" width="38" height="34" fill="#3a3430"/><circle cx="{px+24}" cy="{py+18}" r="7" fill="#7d5744"/><path d="M{px+10} {py+39}q14 -14 28 0z" fill="#7d5744"/></g>'
    s += '<path d="M190 106Q230 120 256 102T322 112M190 106Q220 160 262 176M322 112Q330 140 322 150" fill="none" stroke="#c0202f" stroke-width="2"/>'
    s += '<text x="246" y="132" font-family="PJ Hand" font-size="22" fill="#1f3f86">who?</text>'
    s += at(A.stand(76, 392, "teal", "#1d1410", "short", "#b98462", "#1f1d21", pose="write", cls="an-breathe", tie="#c0202f"), 76, 392, 0.9)
    return svg(w, h, s), w, h


def cl_map():
    w, h = 430, 320
    s = A.floor_shadow(215, h - 6, 205)
    s += A.desk_front(30, 238, 370, 80) + A.desk_slab(30, 232, 370)
    s += A.monitor_front(70, 96, 170, 108, A.screen_map(70, 96, 170, 108))
    s += A.keyboard(104, 230, 90) + A.papers(268, 230, 70, 4, 4) + A.mug(360, 232)
    s += A.bust(310, 256, "brown", "#2b1c12", "short", "#6b4a3a", back=True, cls="an-breathe")
    s += A.chair_back(310, 196, 92, 130)
    return svg(w, h, s), w, h


def cl_lead():
    w, h = 220, 380
    s = A.floor_shadow(110, h - 6, 70, 8)
    s += at(A.stand(110, 372, "burg", "#171010", "bun", "#6b4a3a", "#1b1a1e", pose="mug", cls="an-breathe"), 110, 372, 0.9)
    return svg(w, h, s), w, h


def cl_reader2():
    w, h = 220, 380
    s = A.floor_shadow(110, h - 6, 70, 8)
    paper = '<rect x="86" y="196" width="46" height="60" fill="#e9dfc6" stroke="#0007" transform="rotate(5 110 226)"/>'
    s += at(A.stand(110, 372, "olive", "#2a2018", "short", "#b98462", "#242225", pose="hold", cls="an-breathe", prop=paper), 110, 372, 0.9)
    return svg(w, h, s), w, h


def cl_lean():
    w, h = 220, 380
    s = A.floor_shadow(110, h - 6, 70, 8)
    s += at(A.stand(110, 372, "slate", "#14100d", "short", "#5e4033", "#1c1b20", pose="arms", cls="an-breathe", tie="#c9a85a"), 110, 372, 0.9)
    return svg(w, h, s), w, h


def cl_cabs():
    w, h = 230, 240
    s = A.floor_shadow(115, h - 6, 110, 8) + A.cabinet(10, 24, 100, 216, 4) + A.cabinet(120, 52, 100, 188, 3)
    s += A.papers(124, 50, 60, 3, 3)
    return svg(w, h, s), w, h


def cl_plant():
    w, h = 230, 270
    return svg(w, h, A.floor_shadow(115, h - 6, 60, 8) + A.plant(115, h - 4)), w, h


def cl_cooler():
    w, h = 110, 330
    s = A.floor_shadow(55, h - 6, 44, 7)
    s += '<rect x="14" y="150" width="82" height="176" rx="5" fill="url(#tm-metal)" stroke="#262a2c" stroke-width="2"/>'
    s += '<path d="M24 12h62l8 40q0 40 -39 40q-39 0 -39 -40z" fill="#8fc4d8" opacity=".55" stroke="#9ed0e0"/><path d="M32 30h46M34 52h42" stroke="#fff" opacity=".25"/>'
    s += '<rect x="26" y="116" width="58" height="34" rx="3" fill="#3a4044"/><circle cx="42" cy="132" r="5" fill="#4a90d9"/><circle cx="68" cy="132" r="5" fill="#d9503a"/>'
    return svg(w, h, s), w, h


def cl_coat():
    w, h = 120, 400
    s = A.floor_shadow(60, h - 6, 44, 6)
    s += '<path d="M60 20V386M30 386H90M60 386L36 396M60 386L84 396" stroke="#1c1511" stroke-width="6" stroke-linecap="round" fill="none"/>'
    s += lit("M60 40Q20 56 22 140L28 230L60 224L92 230L98 140Q100 56 60 40Z", "url(#tj-char)")
    s += '<path d="M60 20q-10 0 -10 10" fill="none" stroke="#1c1511" stroke-width="4"/><path d="M60 224L60 60" stroke="#000" opacity=".3"/>'
    return svg(w, h, s), w, h


def pendant():
    w, h = 140, 260
    s = '<circle cx="70" cy="178" r="96" fill="url(#tl-glow)" opacity=".55"/><path d="M70 0V104" stroke="#1a1410" stroke-width="3"/>'
    s += f'<path d="M34 104h72l22 44H12z" fill="#2a211b" stroke="#0d0806" stroke-width="2"/><path d="M34 104h72l22 44" fill="none" stroke="{RIM}" stroke-width="2" opacity=".6"/>'
    s += '<ellipse cx="70" cy="150" rx="26" ry="9" fill="#ffe2a8"/><ellipse cx="70" cy="150" rx="44" ry="20" fill="url(#tl-glow)"/>'
    return svg(w, h, s), w, h


# ------------------------------------------------------------------ planes
def window(x, y, w, h, seed):
    """The skyline is clamped to the pane by hand: no clipPath, because a clip inside a shared <use> source fails to raster when the plane is drawn small."""
    rnd = random.Random(seed)
    r = w / 2
    path = f"M{n(x)} {n(y+h)}V{n(y+r)}A{n(r)} {n(r)} 0 0 1 {n(x+w)} {n(y+r)}V{n(y+h)}Z"
    s = f'<path d="{path}" fill="url(#tg-night)"/><g>'
    bx = x - 4
    while bx < x + w:
        bw = rnd.randint(26, 56)
        bh = rnd.randint(50, 190)
        x0, x1 = max(bx, x), min(bx + bw, x + w)
        if x1 - x0 > 2:
            s += f'<rect x="{n(x0)}" y="{n(y+h-bh)}" width="{n(x1-x0)}" height="{bh}" fill="#0b1224"/>'
        for _ in range(rnd.randint(3, 9)):
            lx_ = bx + rnd.randint(4, max(5, bw - 8))
            ly_ = y + h - bh + rnd.randint(6, max(7, bh - 12))
            if lx_ >= x and lx_ + 4 <= x + w:
                s += f'<rect x="{n(lx_)}" y="{n(ly_)}" width="4" height="5" fill="#ffd58a" opacity=".85"/>'
        bx += bw + rnd.randint(0, 6)
    s += "</g>"
    s += f'<path d="{path}" fill="none" stroke="#150d0a" stroke-width="12"/><path d="M{n(x+w/2)} {n(y)}V{n(y+h)}M{n(x)} {n(y+h*.55)}H{n(x+w)}" stroke="#150d0a" stroke-width="6"/>'
    s += f'<path d="{path}" fill="none" stroke="{RIM}" stroke-opacity=".35" stroke-width="2" transform="translate(-6 -6)"/>'
    s += f'<rect x="{n(x-12)}" y="{n(y+h)}" width="{n(w+24)}" height="14" fill="#2a1d15" stroke="#0d0806" stroke-width="2"/>'
    return s



# ------------------------------------------------------------------ new life in the room
def jane():
    """A person lying on his back, seen from the side: tapered limbs, a real profile, ankles on the arm of the couch."""
    SK, HAIR, SLV = "#d3a283", "#cfa960", JK["navy"][2]
    g = ""
    # pillow under the head
    g += lit("M52 150Q50 132 70 130H112Q130 132 128 150Z", "#e4dac2")
    # legs: one tapered silhouette, thigh to knee to ankle, resting on the arm
    g += lit("M258 124Q292 120 322 104Q352 90 388 86L394 104Q362 112 332 134Q300 148 270 150L256 150Z", "#252d42")
    g += '<path d="M322 104Q340 98 352 94" stroke="#fff" stroke-opacity=".12" stroke-width="2" fill="none"/>'
    # shoes: the far one first, ankles crossed
    g += '<g class="an-foot" style="transform-origin:392px 98px"><path d="M382 86L400 76Q414 74 420 86L420 98Q410 104 398 102L384 100Z" fill="#1b110d"/><path d="M384 100L398 102Q410 104 420 98" stroke="#0a0604" stroke-width="3" fill="none"/><path d="M402 78Q412 77 417 84" stroke="#ffe2a8" stroke-opacity=".4" stroke-width="1.6" fill="none"/></g>'
    g += '<path d="M376 98L392 90Q406 90 410 100L408 112Q398 116 386 112L378 108Z" fill="#2a1a12"/><path d="M378 108L386 112Q398 116 408 112" stroke="#0a0604" stroke-width="3" fill="none"/>'
    # torso, in profile: chest, belly, hip; the waistcoat runs along the top
    c = lit("M112 150L114 132Q118 116 138 114Q170 108 206 114Q240 118 264 126L272 150Z", "url(#tj-navy)")
    c += '<path d="M134 118Q170 111 206 117Q238 121 258 128L258 134Q236 128 206 124Q170 119 136 126Z" fill="#3d4c6c"/>'
    c += "".join(f'<circle cx="{156+i*24}" cy="{120+i*1.4}" r="2.6" fill="#d8c48e"/>' for i in range(4))
    c += '<path d="M262 126L274 130L274 140L266 136Z" fill="#1c2233" opacity=".5"/>'   # jacket skirt
    # the near arm rests on the belly and holds the cup
    c += A.limb([(128, 134), (172, 142), (204, 124)], SLV, w=16, hand=0)
    c += f'<path d="M198 124Q206 120 212 126Q214 134 206 134Z" fill="{SK}"/>'
    c += A.mug(206, 120, steam=True, col="#efe6d0")
    g += f'<g class="an-chest">{c}</g>'
    # neck, collar, head in profile (face to the ceiling), hair
    g += f'<path d="M110 128L124 128L128 144L108 146Z" fill="{SK}"/><path d="M108 126L126 130L128 144L112 142Z" fill="#e6ddc6"/>'
    g += lit("M64 140Q58 120 74 112Q84 108 90 104L95 94Q99 98 100 104Q104 108 108 107Q112 108 114 113Q117 121 114 130L112 142L90 148Q68 148 64 140Z", SK)
    g += '<path d="M108 120Q112 126 110 134" stroke="#000" stroke-opacity=".18" stroke-width="2" fill="none"/>'   # jaw line
    g += '<ellipse cx="82" cy="128" rx="4" ry="6" fill="#b98462" opacity=".8"/>'                                   # ear
    for cx_, cy_, r_ in [(64, 130, 9), (62, 119, 9), (68, 109, 9), (78, 104, 9), (88, 101, 8), (70, 124, 8), (76, 114, 8), (84, 110, 7)]:
        g += f'<circle cx="{cx_}" cy="{cy_}" r="{r_}" fill="{HAIR}"/><circle cx="{cx_-2}" cy="{cy_-2}" r="{r_*.55:.1f}" fill="#e2c27c" opacity=".55"/>'
    # the forearm across the eyes; elbow to the ceiling
    g += A.limb([(126, 126), (146, 94)], SLV, w=17)
    g += A.limb([(146, 94), (96, 98)], SLV, w=15)
    g += f'<path d="M96 91Q86 92 84 99Q86 107 97 106Z" fill="{SK}"/>'
    return g


def cl_couch():
    """Couch, small table and pot. The figure on it is original and generic."""
    w, h = 540, 250
    s = A.floor_shadow(236, h - 8, 250, 9)
    s += lit("M20 96Q20 74 44 74H376Q400 74 400 96V176H20Z", "#5e3420")
    s += lit("M46 104Q46 88 62 88H358Q374 88 374 104V152H46Z", "#7b4a2d")
    s += '<path d="M210 88V152" stroke="#2a140a" stroke-width="3" opacity=".55"/>'
    s += lit("M26 150H394V190H26Z", "#86522f") + '<path d="M26 190H394" stroke="#1a0c06" stroke-width="3" opacity=".5"/>'
    s += lit("M0 120Q0 100 22 100H56Q78 100 78 120V206H0Z", "#6a3d24")
    s += lit("M342 120Q342 100 364 100H398Q420 100 420 120V206H342Z", "#6a3d24")
    s += '<rect x="10" y="206" width="14" height="22" fill="#1a0f0a"/><rect x="396" y="206" width="14" height="22" fill="#1a0f0a"/>'
    s += jane()
    s += lit("M436 152H536V160H436Z", "#4a2d1c") + '<rect x="486" y="160" width="7" height="68" fill="#1a0f0a"/><ellipse cx="490" cy="230" rx="30" ry="5" fill="#1a0f0a"/>'
    s += lit("M456 140Q456 118 478 118Q500 118 500 140Q500 152 478 152Q456 152 456 140Z", "#e9e0cc")
    s += '<path d="M500 132q22 -8 26 -20" fill="none" stroke="#e9e0cc" stroke-width="5" stroke-linecap="round"/><path d="M456 130q-22 0 -20 14" fill="none" stroke="#e9e0cc" stroke-width="5" stroke-linecap="round"/>'
    s += '<rect x="470" y="110" width="16" height="8" rx="3" fill="#cdbf9e"/><circle cx="478" cy="107" r="4" fill="#cdbf9e"/>'
    s += '<g class="steam"><path d="M478 98q-5 -7 0 -13t0 -12" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/></g>'
    # a second cup, set down beside the pot as the walking agent arrives (tour.js fades it in and lowers it into place); it starts hidden
    s += '<g id="cup2" opacity="0">' + A.mug(516, 152, steam=True, col="#e9e0cc") + '</g>'
    return svg(w, h, s), w, h


def cl_printer():
    w, h = 170, 240
    s = A.floor_shadow(85, h - 6, 76, 7)
    s += A.cabinet(18, 142, 134, 98, 2)
    s += lit("M26 96Q26 84 40 84H130Q144 84 144 96V142H26Z", "#cfd2d4")
    s += '<rect x="40" y="96" width="90" height="10" fill="#2a2e30"/><path d="M52 98H118" stroke="#000" stroke-width="2" opacity=".5"/>'
    s += '<circle cx="130" cy="120" r="3.5" fill="#43e07a" class="pulse"/><rect x="116" y="112" width="8" height="5" fill="#555"/>'
    s += '<g class="outp"><rect x="54" y="100" width="62" height="44" fill="#efe6d0" stroke="#0006" stroke-width=".8"/>' + "".join(f'<path d="M60 {110+i*7}H{96-(i%3)*8}" stroke="#5a5040" stroke-width="1.6"/>' for i in range(4)) + "</g>"
    s += A.papers(52, 82, 62, -3, 4)
    return svg(w, h, s), w, h


def cl_cctv():
    """Ceiling bracket, small grey monitor. The picture scrolls and blinks, nothing more."""
    w, h = 210, 200
    s = '<rect x="96" y="0" width="18" height="52" fill="#1d1d1f"/><rect x="70" y="0" width="70" height="8" fill="#2a2e30"/>'
    s += lit("M14 52H196V176H14Z", "#26292b")
    s += '<defs><clipPath id="tcc"><rect x="24" y="62" width="162" height="104"/></clipPath></defs><rect x="24" y="62" width="162" height="104" fill="#0d1512"/>'
    s += '<g clip-path="url(#tcc)">'
    s += '<path d="M105 80L24 166M105 80L186 166M105 80V166M24 110H186" stroke="#6fe0a0" stroke-opacity=".22" stroke-width="1"/>'
    s += '<g class="cc-walk"><rect x="0" y="116" width="9" height="30" rx="3" fill="#8affc0" opacity=".55"/><circle cx="4.5" cy="110" r="5" fill="#8affc0" opacity=".55"/></g>'
    s += '<rect class="cc-scan" x="24" y="62" width="162" height="14" fill="#6fe0a0" opacity=".13"/>'
    s += '<path d="M24 62H186M24 70H186" stroke="#000" opacity=".0"/>'
    s += "</g>"
    s += '<rect x="24" y="62" width="162" height="104" fill="none" stroke="#000" stroke-opacity=".5"/>'
    s += '<text x="32" y="78" font-family="PJ Type" font-size="10" fill="#8affc0" opacity=".85">CAM 02</text><text x="180" y="160" text-anchor="end" font-family="PJ Type" font-size="10" fill="#8affc0" opacity=".85">03:38</text>'
    s += '<circle cx="176" cy="74" r="3.5" fill="#e0443a" class="ring"/>'
    return svg(w, h, s), w, h


def cl_plane():
    """A paper aeroplane crossing the aisle. It is its own wide billboard, the flight is CSS."""
    w, h = 900, 220
    pl = '<g class="pp"><path d="M0 0L46 -9L12 6Z" fill="#f3ead4" stroke="#0006" stroke-width=".8"/><path d="M0 0L46 -9L14 12Z" fill="#d9cfb8" stroke="#0006" stroke-width=".8"/><path d="M12 6L14 12" stroke="#0006"/></g>'
    return svg(w, h, pl), w, h


def cl_chin():
    w, h = 220, 380
    s = A.floor_shadow(110, h - 6, 70, 8)
    s += at(A.stand(110, 372, "brown", "#1d130d", "short", "#8d6249", "#1b1a1e", pose="chin", cls="an-lean", tie="#8a2a2a"), 110, 372, 0.9)
    return svg(w, h, s), w, h


def rain_html():
    """Rain on the five arched windows: a tall tile of streaks sliding inside an arch, so it composites and never repaints the wall."""
    tile = ("data:image/svg+xml;utf8,"
            "<svg xmlns='http://www.w3.org/2000/svg' width='176' height='196'>"
            + "".join(f"<path d='M{x} {y}l-3 {l}' stroke='%23bcd4ef' stroke-opacity='{o}' stroke-width='1.4' stroke-linecap='round'/>"
                      for x, y, l, o in [(14, 8, 26, .55), (40, 70, 18, .4), (66, 30, 30, .6), (92, 120, 20, .4), (118, 54, 28, .55), (146, 150, 24, .45), (160, 14, 18, .4), (28, 140, 22, .5), (104, 6, 16, .35), (80, 170, 18, .4)])
            + "</svg>")
    out = ""
    for i, z in enumerate([-330, -1050, -1850, -2650, -3250]):
        lx = Z_NEAR - z
        out += (f'<div class="rainwin" style="left:{lx-88}px;top:96px;width:176px;height:392px"><div class="rain" '
                f'style="background-image:url(&quot;{tile}&quot;);animation-duration:{.62+.07*(i%3)}s;animation-delay:{-i*.21}s"></div></div>')
    return out


def cork(x, y, w, h, seed=8):
    rnd = random.Random(seed)
    s = f'<rect x="{x-10}" y="{y-10}" width="{w+20}" height="{h+20}" rx="4" fill="#3a2418" stroke="#0d0806" stroke-width="2"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#b0824f"/>'
    for _ in range(90):
        s += f'<circle cx="{n(x+rnd.random()*w)}" cy="{n(y+rnd.random()*h)}" r="{n(rnd.random()*1.8+.6)}" fill="#7a5632" opacity=".45"/>'
    pts = []
    for i in range(9):
        px = x + 18 + (i % 5) * (w - 36) / 4.6 + rnd.randint(-8, 8)
        py = y + 16 + (i // 5) * (h / 2.05) + rnd.randint(-6, 6)
        pts.append((px + 21, py + 8))
        s += f'<g transform="rotate({rnd.randint(-8,8)} {n(px+21)} {n(py+26)})"><rect x="{n(px)}" y="{n(py)}" width="42" height="52" fill="#fffaf0" stroke="#0004"/><rect x="{n(px+4)}" y="{n(py+4)}" width="34" height="34" fill="#3a3430"/><circle cx="{n(px+21)}" cy="{n(py+17)}" r="6.5" fill="#6b4a3a"/><path d="M{n(px+9)} {n(py+38)}q12 -14 24 0z" fill="#6b4a3a"/></g>'
        s += f'<circle cx="{n(px+21)}" cy="{n(py+3)}" r="3.2" fill="#c0202f"/>'
    d = "M" + "L".join(f"{n(a)} {n(b)}" for a, b in [pts[0], pts[3], pts[1], pts[6], pts[4], pts[8], pts[2]])
    s += f'<path d="{d}" fill="none" stroke="#c0202f" stroke-width="2" opacity=".9"/>'
    return s


def wall_left():
    W, H = 3700, 720
    s = f'<rect width="{W}" height="{H}" fill="url(#tx-brick)"/>'
    s += f'<rect width="{W}" height="{H}" fill="url(#tw-fade)"/>'
    for i, z in enumerate([-330, -1050, -1850, -2650, -3250]):
        lx = Z_NEAR - z
        s += f'<ellipse cx="{lx}" cy="260" rx="170" ry="260" fill="url(#tl-cool)" opacity=".28"/>'
        s += window(lx - 88, 96, 176, 392, i + 1)
    s += cork(2420 - 125 + 0, 210, 250, 170, 3)
    s += f'<rect y="{H-30}" width="{W}" height="30" fill="#1a0f0b"/><path d="M0 {H-30}H{W}" stroke="{RIM}" stroke-opacity=".25" stroke-width="2"/>'
    for z in (-330, -1050, -2650):
        lx = Z_NEAR - z
        s += f'<rect x="{lx-70}" y="560" width="140" height="130" rx="3" fill="#cfd4d6" stroke="#2a2e30" stroke-width="2"/>' + "".join(f'<path d="M{lx-62+i*14} 566V684" stroke="#8a9296" stroke-width="3"/>' for i in range(10))
    return svg(W, H, s)


def wall_right():
    W, H = 3700, 720
    s = f'<rect width="{W}" height="{H}" fill="url(#tx-brick)"/><rect width="{W}" height="{H}" fill="url(#tw-fade)"/>'

    def glass_room(x0, x1, seed, blinds, people):
        o = f'<rect x="{x0}" y="70" width="{x1-x0}" height="624" fill="#2a1d15"/>'
        o += f'<rect x="{x0}" y="70" width="{x1-x0}" height="300" fill="#4a3526" opacity=".6"/>'
        o += f'<rect x="{x0+(x1-x0)*.22}" y="170" width="{(x1-x0)*.34}" height="150" fill="url(#tb-board)" stroke="#262a2c" stroke-width="3"/><path d="M{x0+(x1-x0)*.25} 200h{(x1-x0)*.25}M{x0+(x1-x0)*.25} 230h{(x1-x0)*.18}" stroke="#2b4a8a" stroke-width="3"/>'
        o += f'<ellipse cx="{(x0+x1)/2}" cy="600" rx="{(x1-x0)*.34}" ry="34" fill="#5a3a22" stroke="#1e1209" stroke-width="3"/>'
        for k, (fx, jk, hs, back) in enumerate(people):
            cx = x0 + (x1 - x0) * fx
            o += at(A.bust(cx, 594, jk, "#1a120e", hs, "#7d5744", back=back, cls="an-breathe"), cx, 594, .85)
        o += at(A.stand(x0 + (x1 - x0) * .62, 676, "navy", "#20160f", "short", "#9a6c52", "#17151a", pose="point", cls="an-breathe"), x0 + (x1 - x0) * .62, 676, .9) if seed == 1 else ""
        o += f'<rect x="{x0}" y="70" width="{x1-x0}" height="624" fill="url(#tg-glass)"/>'
        o += f'<path d="M{x0+60} 70L{x0+200} 70L{x0+20} 694L{x0-40} 694Z" fill="#fff" opacity=".05"/><path d="M{x0+340} 70L{x0+420} 70L{x0+240} 694L{x0+180} 694Z" fill="#fff" opacity=".04"/>'
        if blinds:
            for bx, bw in blinds:
                o += f'<rect x="{bx}" y="76" width="{bw}" height="{blinds_h}" fill="url(#tp-blind)" opacity=".92"/>'
                o += "".join(f'<path d="M{bx} {80+i*12}H{bx+bw}" stroke="#6a5f48" stroke-width="2"/>' for i in range(blinds_h // 12))
        o += f'<rect x="{x0}" y="62" width="{x1-x0}" height="14" fill="#2a2e30"/><rect x="{x0}" y="686" width="{x1-x0}" height="14" fill="#2a2e30"/>'
        k = x0
        while k <= x1 + 1:
            o += f'<rect x="{k-5}" y="62" width="10" height="638" fill="#33383b" stroke="#111" stroke-width="1"/>'
            k += (x1 - x0) / round((x1 - x0) / 200)
        return o

    blinds_h = 220
    s += glass_room(2000, 3200, 1, [(2200, 200), (2800, 200)], [(.2, "burg", "bob", False), (.34, "slate", "short", True), (.5, "olive", "bun", False), (.78, "char", "short", True)])
    blinds_h = 330
    s += glass_room(200, 900, 2, [(200, 350)], [(.5, "navy", "short", True)])
    s += '<rect x="1040" y="140" width="220" height="552" fill="#2b1d14" stroke="#0d0806" stroke-width="4"/><rect x="1060" y="170" width="180" height="140" fill="#9aa3a8" opacity=".18"/><circle cx="1220" cy="430" r="8" fill="#c9a85a"/>'
    s += '<rect x="1080" y="96" width="140" height="28" fill="#1a0f0b"/><text x="1150" y="116" text-anchor="middle" font-family="PJ Type" font-size="17" fill="#e8d8a8">ARCHIVE</text>'
    s += "".join(A.cabinet(1320 + i * 112, 420, 104, 272, 4) for i in range(5))
    s += A.cabinet(2000 - 0, 0, 0, 0, 1) if False else ""
    s += '<rect x="3300" y="360" width="26" height="86" rx="5" fill="#b5242c" stroke="#3a0a0e" stroke-width="2"/><rect x="3304" y="344" width="18" height="18" fill="#222"/>'
    s += '<rect x="3380" y="170" width="200" height="140" fill="#b0824f" stroke="#3a2418" stroke-width="8"/>' + "".join(f'<rect x="{3396+(i%4)*46}" y="{184+(i//4)*58}" width="34" height="44" fill="#fffaf0" transform="rotate({(i*7)%9-4} {3413+(i%4)*46} {206+(i//4)*58})"/>' for i in range(8))
    s += f'<rect y="{H-30}" width="{W}" height="30" fill="#1a0f0b"/>'
    return svg(W, H, s)


def wall_back():
    W, H = 1800, 720
    s = f'<rect width="{W}" height="{H}" fill="url(#tx-brick)"/><rect width="{W}" height="{H}" fill="url(#tw-fade)"/>'
    s += '<rect x="60" y="150" width="140" height="548" fill="#2b1d14" stroke="#0d0806" stroke-width="4"/><circle cx="176" cy="430" r="8" fill="#c9a85a"/><rect x="82" y="108" width="96" height="26" fill="#1a0f0b"/><text x="130" y="127" text-anchor="middle" font-family="PJ Type" font-size="14" fill="#e8d8a8">EXIT</text>'
    s += '<g transform="translate(1590 170)"><circle r="64" fill="#efe6d0" stroke="#1a0f0b" stroke-width="7"/>' + "".join(f'<path d="M0 -58V-50" stroke="#1a0f0b" stroke-width="3" transform="rotate({i*30})"/>' for i in range(12)) + '<path d="M0 0V-42" transform="rotate(109)" stroke="#1a0f0b" stroke-width="6" stroke-linecap="round"/><path d="M0 0V-48" transform="rotate(228)" stroke="#1a0f0b" stroke-width="4" stroke-linecap="round"/><circle r="5" fill="#b01e2f"/></g>'
    s += f'<rect y="{H-30}" width="{W}" height="30" fill="#1a0f0b"/>'
    s += A.cabinet(1460, 440, 120, 250, 4) + A.cabinet(1590, 470, 110, 220, 3)
    return svg(W, H, s)


def floor():
    W, H = 1800, 3700
    rnd = random.Random(12)
    s = f'<rect width="{W}" height="{H}" fill="#4a2f1d"/>'
    x = 0
    cols = ["#523420", "#4a2f1d", "#5a3a23", "#47301f"]
    while x < W:
        pw = 60
        s += f'<rect x="{x}" y="0" width="{pw}" height="{H}" fill="{cols[(x//60)%4]}"/>'
        yy = rnd.randint(0, 260)
        while yy < H:
            s += f'<path d="M{x} {yy}h{pw}" stroke="#1e1108" stroke-width="2" opacity=".55"/>'
            yy += rnd.randint(260, 520)
        s += f'<path d="M{x} 0V{H}" stroke="#1e1108" stroke-width="1.4" opacity=".6"/>'
        x += pw
    s += '<rect x="780" y="0" width="240" height="3700" fill="#4a1c22"/><rect x="790" y="0" width="220" height="3700" fill="none" stroke="#c9a85a" stroke-width="3" opacity=".7"/><rect x="800" y="0" width="200" height="3700" fill="none" stroke="#c9a85a" stroke-width="1.2" opacity=".5"/>'
    s += "".join(f'<path d="M830 {y}l70 -26l70 26l-70 26z" fill="none" stroke="#c9a85a" stroke-width="1.6" opacity=".3"/>' for y in range(60, 3600, 160))
    lampz = [(-230, -420), (230, -1000), (-230, -1600), (230, -2200), (-230, -2800), (230, -3300)]
    for lx, lz in lampz:
        s += f'<ellipse cx="{900+lx}" cy="{lz+3500+120}" rx="420" ry="340" fill="url(#tl-glow)" opacity=".42"/>'
    for z in (-330, -1050, -1850, -2650, -3250):
        y0 = z + 3500 - 90
        s += f'<path d="M0 {y0}L0 {y0+180}L560 {y0+520}L560 {y0+340}Z" fill="url(#tf-win)"/>'
    s += f'<rect width="{W}" height="{H}" fill="url(#tf-far)"/>'
    return svg(W, H, s)


def ceiling():
    W, H = 1800, 3700
    s = f'<rect width="{W}" height="{H}" fill="#150e0a"/>'
    for y in range(0, H, 460):
        s += f'<rect x="0" y="{y}" width="{W}" height="46" fill="#2a1b12"/><rect x="0" y="{y+46}" width="{W}" height="8" fill="#000" opacity=".4"/>'
    s += '<rect x="880" y="0" width="140" height="3700" fill="#211611"/><path d="M880 0V3700M1020 0V3700" stroke="#000" opacity=".5"/>'
    return svg(W, H, s)


DOOR_W, DOOR_TOP = 248, 600          # the doorway in the wall's own pixels: 248 wide, from y=600 (world y=-100) down to the floor
DOOR_Y = -700 + DOOR_TOP              # = -100 in world space
LEAF_W, LEAF_H = 240, 396


def tick_marks(cx, cy):
    out = ""
    for k in range(12):
        a = math.radians(k * 30)
        r1, r2 = 43, (50 if k % 3 == 0 else 48)
        out += f'<path d="M{cx+math.sin(a)*r1:.1f} {cy-math.cos(a)*r1:.1f}L{cx+math.sin(a)*r2:.1f} {cy-math.cos(a)*r2:.1f}" stroke="#2a1f08" stroke-width="{3 if k%3==0 else 1.5}"/>'
    return out


def doorwall():
    """The wall the walk begins on: painted plaster over a wainscot, an architrave, an IN SESSION lamp, sconces, a clock, a notice board.
    Everything is flat paint; the thickness of the wall (the reveal) is built from separate planes inside the room."""
    W, H = 3200, 1000
    ox, ht = W / 2, DOOR_TOP
    rnd = random.Random(14)
    s = ('<defs>'
         f'<mask id="tdm"><rect width="{W}" height="{H}" fill="#fff"/><rect x="{ox-DOOR_W/2}" y="{ht}" width="{DOOR_W}" height="{H-ht}" fill="#000"/></mask>'
         '<linearGradient id="tdw-up" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#132227"/><stop offset=".6" stop-color="#1d3237"/><stop offset="1" stop-color="#193035"/></linearGradient>'
         '<linearGradient id="tdw-lo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#33261a"/><stop offset="1" stop-color="#150f0a"/></linearGradient>'
         '<linearGradient id="tdw-wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b4a2c"/><stop offset=".5" stop-color="#4a3220"/><stop offset="1" stop-color="#2c1d11"/></linearGradient>'
         '<linearGradient id="tdw-edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".62"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="tdw-halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffcf8a" stop-opacity=".5"/><stop offset=".45" stop-color="#f0a850" stop-opacity=".16"/><stop offset="1" stop-color="#f0a850" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="tdw-lamp" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".75"/><stop offset=".4" stop-color="#f0a850" stop-opacity=".22"/><stop offset="1" stop-color="#f0a850" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="tdw-cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffcf8a" stop-opacity=".38"/><stop offset="1" stop-color="#ffcf8a" stop-opacity="0"/></linearGradient>'
         '<linearGradient id="tdw-steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5d686d"/><stop offset=".45" stop-color="#8b979c"/><stop offset="1" stop-color="#3a4348"/></linearGradient>'
         '</defs>')
    s += f'<g mask="url(#tdm)"><rect width="{W}" height="{H}" fill="url(#tdw-up)"/>'
    # plaster: faint horizontal trowel marks and flecks, so the paint is not a flat fill
    for _ in range(46):
        y = rnd.randint(30, 740); x = rnd.randint(0, W - 400); w = rnd.randint(120, 520)
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{rnd.choice([1,1,2,3])}" fill="{rnd.choice(["#fff","#000"])}" opacity="{rnd.choice([.025,.035,.05])}"/>'
    for _ in range(380):
        s += f'<circle cx="{rnd.randint(0,W)}" cy="{rnd.randint(0,750)}" r="{rnd.choice([.8,1,1.3,1.8])}" fill="{rnd.choice(["#000","#9fc2c6"])}" opacity="{rnd.choice([.05,.07,.1])}"/>'
    # conduit with clamps, and the drips of rust under them
    s += f'<rect x="0" y="86" width="{W}" height="16" fill="url(#tdw-steel)" opacity=".8"/><rect x="0" y="86" width="{W}" height="2" fill="#c9d3d6" opacity=".25"/><rect x="0" y="102" width="{W}" height="9" fill="#000" opacity=".16"/>'
    for x in range(40, W, 330):
        s += f'<rect x="{x}" y="80" width="14" height="28" rx="2" fill="#2b3338"/><rect x="{x+4}" y="108" width="3" height="{rnd.randint(30,90)}" fill="#5a3322" opacity=".28"/>'
    # wainscot
    s += f'<rect x="0" y="760" width="{W}" height="194" fill="url(#tdw-lo)"/>'
    for x in range(0, W, 150):
        s += (f'<rect x="{x+14}" y="786" width="122" height="144" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="3"/>'
              f'<path d="M{x+16} 788H{x+134}M{x+16} 788V928" stroke="#ffcf8a" stroke-opacity=".08" stroke-width="2"/>')
    s += f'<rect x="0" y="748" width="{W}" height="14" fill="url(#tdw-wood)"/><rect x="0" y="748" width="{W}" height="2" fill="#e8c48a" opacity=".3"/><rect x="0" y="762" width="{W}" height="10" fill="#000" opacity=".3"/>'
    s += f'<rect x="0" y="954" width="{W}" height="46" fill="#0b0806"/><rect x="0" y="954" width="{W}" height="3" fill="#ffcf8a" opacity=".12"/>'
    s += '</g>'

    # ---- things on the wall (drawn over the mask: none of them sit inside the doorway)
    # sconces
    for sx in (ox - 560, ox + 560):
        s += (f'<ellipse cx="{sx}" cy="{ht-30}" rx="250" ry="300" fill="url(#tdw-lamp)"/>'
              f'<path d="M{sx-34} {ht-72}L{sx+34} {ht-72}L{sx+54} {ht+16}L{sx-54} {ht+16}Z" fill="#f4dca4"/><path d="M{sx-34} {ht-72}L{sx+34} {ht-72}L{sx+54} {ht+16}L{sx-54} {ht+16}Z" fill="url(#tdw-cone)"/>'
              f'<rect x="{sx-6}" y="{ht+16}" width="12" height="32" fill="#2b2118"/><rect x="{sx-26}" y="{ht-86}" width="52" height="14" rx="3" fill="#2b2118"/>'
              f'<path d="M{sx-54} {ht+16}L{sx-210} {ht+330}L{sx+210} {ht+330}L{sx+54} {ht+16}Z" fill="url(#tdw-cone)" opacity=".6"/>')
    # the doorway's architrave: a wide moulded band, a cornice, and the lamp above it
    ax0, ax1 = ox - DOOR_W / 2 - 30, ox + DOOR_W / 2 + 30
    s += (f'<path d="M{ax0} {H-46}V{ht-30}H{ax1}V{H-46}H{ax1-30}V{ht}H{ax0+30}V{H-46}Z" fill="url(#tdw-wood)" stroke="#0d0806" stroke-width="3"/>'
          f'<path d="M{ax0+3} {H-46}V{ht-27}H{ax1-3}" fill="none" stroke="#e8c48a" stroke-opacity=".32" stroke-width="2"/>'
          f'<path d="M{ax0+30} {H-46}V{ht}H{ax1-30}V{H-46}" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="3"/>'
          f'<rect x="{ax0-26}" y="{ht-62}" width="{ax1-ax0+52}" height="32" fill="url(#tdw-wood)" stroke="#0d0806" stroke-width="3"/><rect x="{ax0-26}" y="{ht-62}" width="{ax1-ax0+52}" height="3" fill="#e8c48a" opacity=".4"/>'
          f'<rect x="{ax0-26}" y="{ht-30}" width="{ax1-ax0+52}" height="12" fill="#000" opacity=".3"/>')
    lx, ly = ox, ht - 140
    s += (f'<ellipse cx="{lx}" cy="{ly}" rx="260" ry="120" fill="url(#tdw-lamp)"/>'
          f'<rect x="{lx-112}" y="{ly-30}" width="224" height="60" rx="4" fill="#120c08" stroke="#8a6a2a" stroke-width="3"/>'
          f'<rect x="{lx-102}" y="{ly-21}" width="204" height="42" rx="2" fill="#5a2a10"/><rect x="{lx-102}" y="{ly-21}" width="204" height="42" rx="2" fill="#ffb25a" opacity=".55"/>'
          f'<text x="{lx}" y="{ly+8}" text-anchor="middle" font-family="PJ Type" font-size="21" letter-spacing="4" fill="#2a1206">IN SESSION</text>')
    # brass plate, right of the door
    px = ox + 200
    s += (f'<rect x="{px}" y="720" width="190" height="62" fill="#c9a85a" stroke="#4a3715" stroke-width="3"/><rect x="{px+4}" y="724" width="182" height="54" fill="none" stroke="#fff" stroke-opacity=".28"/>'
          f'<text x="{px+95}" y="748" text-anchor="middle" font-family="PJ Type" font-size="17" fill="#2a1f08">CASE ROOM 2</text><text x="{px+95}" y="768" text-anchor="middle" font-family="PJ Type" font-size="10.5" fill="#2a1f08">After hours: knock</text>'
          + "".join(f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="#6b5420"/>' for cx, cy in [(px+8, 728), (px+182, 728), (px+8, 774), (px+182, 774)]))
    # the clock says what the timecode says
    cx, cy = ox + 880, ht - 250
    s += (f'<circle cx="{cx+5}" cy="{cy+9}" r="62" fill="#000" opacity=".3"/><circle cx="{cx}" cy="{cy}" r="60" fill="#8a6a2a" stroke="#2b2118" stroke-width="3"/><circle cx="{cx}" cy="{cy}" r="52" fill="#efe6cf"/>'
          + tick_marks(cx, cy)
          + f'<path d="M{cx} {cy}L{cx+math.sin(math.radians(109))*28:.1f} {cy-math.cos(math.radians(109))*28:.1f}" stroke="#1a120a" stroke-width="5" stroke-linecap="round"/>'
          f'<path d="M{cx} {cy}L{cx+math.sin(math.radians(228))*42:.1f} {cy-math.cos(math.radians(228))*42:.1f}" stroke="#1a120a" stroke-width="3" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="4" fill="#7a1f2b"/>')
    # a notice board, left
    bx, by = ox - 1000, ht - 180
    s += (f'<rect x="{bx-10}" y="{by-10}" width="330" height="236" fill="url(#tdw-wood)" stroke="#0d0806" stroke-width="3"/><rect x="{bx}" y="{by}" width="310" height="216" fill="#8a6a45"/><rect x="{bx}" y="{by}" width="310" height="216" fill="#000" opacity=".1"/>')
    for i, (px_, py_, pw, ph, rot) in enumerate([(14, 16, 92, 120, -3), (120, 22, 84, 66, 2), (216, 14, 80, 104, -1.5), (122, 104, 90, 90, 3), (22, 148, 76, 56, 1.5)]):
        s += (f'<g transform="rotate({rot} {bx+px_+pw/2} {by+py_+ph/2})"><rect x="{bx+px_+2}" y="{by+py_+3}" width="{pw}" height="{ph}" fill="#000" opacity=".25"/><rect x="{bx+px_}" y="{by+py_}" width="{pw}" height="{ph}" fill="#efe6cf"/>'
              + "".join(f'<rect x="{bx+px_+8}" y="{by+py_+12+k*11}" width="{pw-16-(k*7)%22}" height="2.4" fill="#2a2420" opacity=".55"/>' for k in range((ph-16)//11))
              + f'<circle cx="{bx+px_+pw/2}" cy="{by+py_+5}" r="3.2" fill="#b01e2f"/></g>')
    # fire extinguisher on its bracket
    ex = ox - 226
    s += (f'<rect x="{ex-5}" y="705" width="10" height="42" fill="#2b2118"/><rect x="{ex-30}" y="770" width="60" height="150" rx="16" fill="#9a1d26" stroke="#2a0a0e" stroke-width="2.5"/><rect x="{ex-30}" y="770" width="20" height="150" rx="10" fill="#fff" opacity=".12"/>'
          f'<rect x="{ex-14}" y="744" width="28" height="30" rx="4" fill="#1d2123"/><path d="M{ex+12} 752Q{ex+44} 756 {ex+42} 800" fill="none" stroke="#111" stroke-width="5"/><rect x="{ex-20}" y="822" width="40" height="40" fill="#efe6cf" opacity=".85"/>'
          f'<path d="M{ex-9} 842h18M{ex} 833v18" stroke="#9a1d26" stroke-width="3"/><rect x="{ex-5}" y="705" width="10" height="3" fill="#fff" opacity=".2"/>')
    # coat hooks, far right
    kx = ox + 1120
    s += f'<rect x="{kx}" y="600" width="260" height="16" fill="url(#tdw-wood)" stroke="#0d0806" stroke-width="2"/>'
    for i, (hx, col) in enumerate([(30, "#241c18"), (110, "#2c2f36"), (200, None)]):
        s += f'<circle cx="{kx+hx}" cy="610" r="5" fill="#c9a85a"/>'
        if col:
            s += f'<path d="M{kx+hx-6} 614Q{kx+hx-46} 640 {kx+hx-38} 790L{kx+hx+38} 790Q{kx+hx+46} 640 {kx+hx+6} 614Z" fill="{col}" stroke="#000" stroke-opacity=".5"/><path d="M{kx+hx} 620V788" stroke="#000" stroke-opacity=".35"/>'
    # the wall falls off into darkness at both ends, and light pools around the doorway
    s += f'<rect x="0" y="0" width="760" height="{H}" fill="url(#tdw-edge)"/>'
    s += f'<g transform="translate({W} 0) scale(-1 1)"><rect x="0" y="0" width="760" height="{H}" fill="url(#tdw-edge)"/></g>'
    s += f'<ellipse cx="{ox}" cy="{ht+190}" rx="900" ry="640" fill="url(#tdw-halo)"/>'
    return svg(W, H, s)


def door_leaf(back=False):
    """The door itself: a panelled slab with a reeded, frosted window lit from the room. Back=True is the room-side face."""
    w, h = LEAF_W, LEAF_H
    # the filter and gradient are used by the front face only; drawing them on the back too would give the page two elements with the same id
    s = ('' if back else '<defs><filter id="tbl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3.2"/></filter>'
         '<linearGradient id="tdl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe0a8"/><stop offset=".6" stop-color="#f2b060"/><stop offset="1" stop-color="#c9772c"/></linearGradient></defs>')
    s += f'<rect width="{w}" height="{h}" fill="url(#tdw-wood)" stroke="#0d0806" stroke-width="3"/>'
    s += f'<rect x="3" y="3" width="{w-6}" height="{h-6}" fill="none" stroke="#e8c48a" stroke-opacity=".22" stroke-width="2"/>'
    wx, wy, ww, wh = 26, 30, w - 52, 226
    if not back:
        s += f'<rect x="{wx-6}" y="{wy-6}" width="{ww+12}" height="{wh+12}" fill="#1d130b" stroke="#000" stroke-width="2"/><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="url(#tdl)"/>'
        # what is behind the glass: a figure crossing, one at a desk, the edge of a desk lamp
        s += (f'<clipPath id="tdc"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><g clip-path="url(#tdc)"><g filter="url(#tbl)" fill="#3a1d0c" opacity=".9">'
              f'<g class="shade s1"><ellipse cx="78" cy="118" rx="15" ry="19"/><path d="M70 134h16v10Q124 152 126 190V260H32V190Q34 152 70 144Z"/></g>'
              f'<g class="shade s2"><ellipse cx="164" cy="168" rx="13" ry="17"/><path d="M158 182h12v8Q198 196 198 226V260H130V226Q130 196 158 190Z"/></g>'
              f'<rect x="{wx}" y="226" width="{ww}" height="40" opacity=".8"/></g></g>')
        s += "".join(f'<rect x="{wx+i*6}" y="{wy}" width="3" height="{wh}" fill="{"#fff" if i%2 else "#000"}" opacity="{.16 if i%2 else .07}"/>' for i in range(ww // 6))
        s += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="2"/>'
        s += f'<text x="{w/2}" y="{wy+44}" text-anchor="middle" font-family="PJ Type" font-size="19" letter-spacing="2" fill="#2a1408" opacity=".88">CASE ROOM 2</text><path d="M{wx+30} {wy+54}H{w-wx-30}" stroke="#2a1408" stroke-opacity=".6" stroke-width="1.5"/>'
    else:
        s += f'<rect x="{wx-6}" y="{wy-6}" width="{ww+12}" height="{wh+12}" fill="#1d130b"/><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="#b27a3c"/>'
        s += "".join(f'<rect x="{wx+i*6}" y="{wy}" width="3" height="{wh}" fill="{"#fff" if i%2 else "#000"}" opacity="{.12 if i%2 else .06}"/>' for i in range(ww // 6))
    # lower panels, kick plate, hinges, lever
    for px_, pw in ((26, 88), (126, 88)):
        s += f'<rect x="{px_}" y="282" width="{pw}" height="74" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="3"/><path d="M{px_+2} 284H{px_+pw-2}" stroke="#e8c48a" stroke-opacity=".18" stroke-width="2"/>'
    s += f'<rect x="4" y="{h-30}" width="{w-8}" height="26" fill="#c9a85a" stroke="#4a3715" stroke-width="2"/><path d="M6 {h-26}H{w-6}" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>'
    hx = 0 if not back else w - 10
    for yy in (44, 190, 320):
        s += f'<rect x="{hx}" y="{yy}" width="10" height="34" fill="#c9a85a" stroke="#4a3715" stroke-width="1.5"/>'
    lx = w - 44 if not back else 34
    s += f'<rect x="{lx-4}" y="262" width="26" height="64" rx="3" fill="#c9a85a" stroke="#4a3715" stroke-width="2"/><rect x="{lx+2}" y="288" width="60" height="9" rx="4" fill="url(#tm-metal)" stroke="#262a2c" stroke-width="1.5" transform="{"" if not back else "translate(-44 0)"}"/>'
    return svg(w, h, s), w, h


def corridor_floor():
    """The corridor outside: dark linoleum, a worn runner, and a pool of light from the door (drawn soft, no hard edges)."""
    W, H = 3200, 600
    rnd = random.Random(21)
    s = ('<defs><filter id="tsf" filterUnits="userSpaceOnUse" x="1000" y="-40" width="1200" height="700"><feGaussianBlur stdDeviation="26"/></filter>'
         '<linearGradient id="tfl-fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset=".55" stop-color="#000" stop-opacity=".25"/><stop offset="1" stop-color="#000" stop-opacity=".82"/></linearGradient>'
         '<linearGradient id="tfl-spill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffcf8a" stop-opacity=".95"/><stop offset=".5" stop-color="#f0a850" stop-opacity=".32"/><stop offset="1" stop-color="#f0a850" stop-opacity="0"/></linearGradient></defs>')
    s += f'<rect width="{W}" height="{H}" fill="#0d1517"/>'
    for r in range(0, H // 100):
        for c in range(0, W // 100):
            if (r + c) % 2:
                s += f'<rect x="{c*100}" y="{r*100}" width="100" height="100" fill="#13201f"/>'
    s += "".join(f'<path d="M{x} 0V{H}" stroke="#000" stroke-opacity=".5" stroke-width="3"/>' for x in range(0, W, 100)) + "".join(f'<path d="M0 {y}H{W}" stroke="#000" stroke-opacity=".5" stroke-width="3"/>' for y in range(0, H, 100))
    for _ in range(140):
        s += f'<rect x="{rnd.randint(0,W)}" y="{rnd.randint(0,H)}" width="{rnd.randint(14,60)}" height="{rnd.choice([1,2,2])}" fill="#fff" opacity="{rnd.choice([.03,.05])}"/>'
    # the runner, ending at the door sill, with gold edge lines
    s += ('<rect x="1410" y="0" width="380" height="600" fill="#2a1015"/><rect x="1410" y="0" width="380" height="600" fill="#000" opacity=".18"/>'
          '<path d="M1424 0V600M1776 0V600" stroke="#8a6a2a" stroke-width="3" opacity=".8"/><path d="M1436 0V600M1764 0V600" stroke="#8a6a2a" stroke-width="1.2" opacity=".6"/>')
    s += "".join(f'<path d="M1410 {y}H1790" stroke="#000" stroke-opacity=".22" stroke-width="2"/>' for y in range(50, 600, 50))
    # the pool of light, soft-edged: a wedge, a hot patch at the sill, and the door's own shape
    s += ('<g class="spill"><g filter="url(#tsf)"><path d="M1476 0H1724L1950 560H1250Z" fill="url(#tfl-spill)"/><ellipse cx="1600" cy="20" rx="160" ry="46" fill="#ffe1a8" opacity=".6"/></g></g>')
    s += f'<rect width="{W}" height="{H}" fill="url(#tfl-fade)"/><rect x="0" y="0" width="{W}" height="14" fill="#000" opacity=".35"/>'
    return svg(W, H, s)


def reveal_planes():
    """The wall has thickness: two jambs, a head and a brass sill, 28 deep, drawn inside the room so the doorway has a real depth to walk through."""
    D = 28
    hw = DOOR_W / 2
    wood = lambda w, h, g: svg(w, h, f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7a5632"/><stop offset="1" stop-color="#241810"/></linearGradient></defs>'
                                   f'<rect width="{w}" height="{h}" fill="url(#{g})"/><path d="M0 1H{w}" stroke="#e8c48a" stroke-opacity=".25" stroke-width="2"/>')
    out = []
    jh = 300 - DOOR_Y
    out.append(_pl("pl-jb", wood(D, jh, "tj1"), D, jh, f"translate3d({-hw}px,{DOOR_Y}px,{Z_NEAR}px) rotateY(90deg)"))
    out.append(_pl("pl-jb", wood(D, jh, "tj2"), D, jh, f"translate3d({hw}px,{DOOR_Y}px,{Z_NEAR}px) rotateY(90deg)"))
    head = svg(DOOR_W, D, f'<defs><linearGradient id="tj3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a5632"/><stop offset="1" stop-color="#241810"/></linearGradient></defs><rect width="{DOOR_W}" height="{D}" fill="url(#tj3)"/>')
    out.append(_pl("pl-jb", head, DOOR_W, D, f"translate3d({-hw}px,{DOOR_Y}px,{Z_NEAR}px) rotateX(-90deg)"))
    sill = svg(DOOR_W, D, f'<rect width="{DOOR_W}" height="{D}" fill="#8a6a2a"/><path d="M0 4H{DOOR_W}M0 {D-4}H{DOOR_W}" stroke="#2b2118" stroke-opacity=".7" stroke-width="2"/><path d="M0 {D/2}H{DOOR_W}" stroke="#ffe7a8" stroke-opacity=".35" stroke-width="3"/>')
    out.append(_pl("pl-jb", sill, DOOR_W, D, f"translate3d({-hw}px,300px,{Z_NEAR-D}px) rotateX(90deg)"))
    return "".join(out)


def board():
    W, H = 1200, 760
    s = f'<rect width="{W}" height="{H}" rx="10" fill="url(#tm-metal)" stroke="#1d2123" stroke-width="3"/><rect x="14" y="14" width="{W-28}" height="{H-28}" rx="3" fill="url(#tb-board)"/>'
    s += '<path d="M14 700H1186" stroke="#000" opacity=".08"/><rect x="380" y="738" width="440" height="14" rx="4" fill="#7d868b"/>'
    s += '<rect x="400" y="730" width="60" height="9" rx="3" fill="#b5242c"/><rect x="480" y="731" width="52" height="8" rx="3" fill="#1f3f86"/><rect x="552" y="731" width="52" height="8" rx="3" fill="#111"/>'

    def card(x, y, w, h, rot, inner, tape=True, go=None, label=None):
        """A pinned card. With `go` (a #hash on the page) it is also a link: it lifts and is circled in red marker on hover or focus, and clicking it opens that part of the case file."""
        t = _card(x, y, w, h, rot, inner, tape)
        if not go:
            return t
        hl = f'<rect class="hl" x="{x-9}" y="{y-9}" width="{w+18}" height="{h+18}" rx="10" pathLength="1" fill="none" stroke="#b5242c" stroke-width="3.6" stroke-linecap="round" transform="rotate({rot} {n(x+w/2)} {n(y+h/2)})"/>'
        return f'<g class="bcard" data-go="{go}" data-label="{xesc(label)}">{hl}{t}</g>'

    def _card(x, y, w, h, rot, inner, tape=True):
        t = f'<g transform="rotate({rot} {n(x+w/2)} {n(y+h/2)})"><rect x="{x+3}" y="{y+6}" width="{w}" height="{h}" fill="#000" opacity=".2"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#tp-paper)" stroke="#b9a275" stroke-width="1.4"/>'
        t += inner
        if tape:
            t += f'<rect x="{x+w/2-26}" y="{y-8}" width="52" height="16" fill="#d8c79b" opacity=".85" transform="rotate(-3 {x+w/2} {y})"/>'
        return t + "</g>"

    def typed(x, y, txt, size=15, fill="#2a2420", anchor="start", ls=0):
        return f'<text x="{x}" y="{y}" font-family="PJ Type" font-size="{size}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}">{txt}</text>'

    # --- the subject card at the centre. It is the hero's sheet in miniature: tour.js re-draws everything inside #sj-in from the
    #     live hero layout (sheet pixels, scaled to the card), so the match cut lands on the same paper at every viewport.
    #     These are the 1440-wide defaults.
    CX0, CW, SW, SH = 435, 330, 755, 629
    f = CW / SW
    ch = SH * f
    cy0 = 380 - ch / 2
    bar = lambda i, x, y, w, h, c="rb": f'<rect id="{i}" class="{c}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#15100d"/>'
    tx = lambda i, x, y, size, fill, t: f'<text id="{i}" x="{x}" y="{n(y)}" font-family="PJ Type" font-size="{size}" fill="{fill}">{t}</text>'
    sc = '<g id="subj"><g transform="rotate(-1 600 380)">'
    sc += f'<rect id="sj-sh" x="{CX0+5}" y="{n(cy0+10)}" width="{CW}" height="{n(ch)}" fill="#000" opacity=".28"/>'
    sc += f'<rect id="subj-paper" x="{CX0}" y="{n(cy0)}" width="{CW}" height="{n(ch)}" fill="url(#tp-paper)" stroke="#c4af84" stroke-width="1.6"/>'
    sc += f'<g id="sj-in" transform="translate({CX0} {n(cy0)}) scale({f:.5f})">'
    sc += '<g id="sj-clip" transform="translate(65 14) rotate(4) translate(-13 -32) translate(0 4.56) scale(.7222) translate(6 4)"><path d="M8 40V-2A7 7 0 0 1 22 -2V44A13 13 0 0 1 -4 44V8" transform="translate(0 6)" fill="none" stroke="#8c7b5a" stroke-width="3.6" stroke-linecap="round"/></g>'
    PF = content.get()
    hero, person = PF["hero"], PF["person"]
    # the redaction bars are as wide as the text they cover in the hero (h1 at 118px, uppercase, -.005em; the role lines at 17px; .05em overhang each side)
    bw = lambda t: M.width(t.upper(), "serif", 118, -.005) + 11.8
    rw = lambda t: M.width(t, "type", 17) + 1.7
    sc += tx("sj-t1", 48, 60.7, 14.5, "#2a2420", xesc(hero["typed"][0])) + tx("sj-t2", 48, 81.7, 13.5, "#5e5142", xesc(hero["typed"][1]))
    sc += '<path id="sj-ru1" d="M48 106.75H705" stroke="#a8863a" stroke-width="1.5"/><path id="sj-ru2" d="M48 110.65H705" stroke="#a8863a" stroke-width=".7"/>'
    sc += bar("sj-b1", 42.1, 116.3, bw(person["first"]), 110.4) + bar("sj-b2", 42.1, 222.3, bw(person["last"]), 110.4)
    sc += '<rect id="sj-dash" x="48" y="354" width="70" height="3.5" fill="#7a1f2b"/>'
    sc += bar("sj-b3", 47.2, 379.3, rw(hero["role"][0]), 26.4) + bar("sj-b4", 47.2, 407.3, rw(hero["role"][1]), 26.4)
    sc += '<g id="sj-st" transform="translate(626 79.5) rotate(7)" fill="#7a1f2b" opacity=".92"><rect id="sj-st-o" x="-83.5" y="-28" width="167" height="56" rx="4" fill="none" stroke="#7a1f2b" stroke-width="3"/><rect id="sj-st-i" x="-77.5" y="-22" width="155" height="44" rx="2" fill="none" stroke="#7a1f2b" stroke-width="1"/>'
    sc += f'<text id="sj-st-a" x="0" y="-3.7" text-anchor="middle" font-family="PJ Type" font-size="15" letter-spacing="1.5">{xesc(hero["stamp"][0].upper())}</text><text id="sj-st-b" x="0" y="13.1" text-anchor="middle" font-family="PJ Type" font-size="15" letter-spacing="1.5">{xesc(hero["stamp"][1].upper())}</text></g>'
    sc += '</g></g></g>'
    s += sc

    cases = PF["cases"]
    line = lambda c: c["board"].get("line", "")
    # --- case 001
    inner = "".join(f'<rect x="{80+(i%6)*36}" y="{104+(i//6)*30}" width="28" height="22" fill="{["#7a1f2b","#c9a85a","#46586b","#2f6f6b"][(i*5+i//6)%4]}" opacity="{.45+.1*(i%5)}"/>' for i in range(18))
    inner += typed(70, 84, "Case 001", 13, "#7a1f2b") + f'<text x="70" y="212" font-family="PJ Serif" font-size="{M.fit(cases[0]["title"], "serif", 30, 250):g}" fill="#2a2420">{xesc(cases[0]["title"])}</text>' + (typed(70, 228, xesc(line(cases[0])), M.fit(line(cases[0]), "type", 11.5, 240), "#5e4033") if line(cases[0]) else "")
    s += card(60, 60, 260, 190, -3, inner, go="#case-001", label=f"Case 001: {cases[0]['title']}")
    # --- case 002
    inner = typed(90, 460, "Case 002", 13, "#7a1f2b") + '<path d="M96 480V610H300" fill="none" stroke="#2a2420" stroke-width="2"/><path d="M198 480V610M96 545H300" stroke="#2a2420" stroke-width="1" stroke-dasharray="4 4"/>'
    inner += "".join(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="{c}" opacity=".78"/>' for x, y, r_, c in [(250, 510, 16, "#2f6f6b"), (150, 520, 11, "#c9a85a"), (140, 585, 9, "#7a1f2b"), (252, 584, 13, "#46586b"), (214, 560, 7, "#2f6f6b")])
    inner += f'<text x="90" y="{626 if line(cases[1]) else 640}" font-family="PJ Serif" font-size="{M.fit(cases[1]["title"], "serif", 25, 250):g}" fill="#2a2420">{xesc(cases[1]["title"])}</text>' + (typed(90, 642, xesc(line(cases[1])), M.fit(line(cases[1]), "type", 11.5, 240), "#5e4033") if line(cases[1]) else "")
    s += card(70, 430, 260, 220, 2, inner, go="#case-002", label=f"Case 002: {cases[1]['title']}")
    # --- case 003
    inner = typed(900, 430, "Case 003", 13, "#7a1f2b") + '<path d="M890 560Q960 470 1020 520T1110 470" fill="none" stroke="#46586b" stroke-width="9" stroke-linecap="round"/><path d="M890 560Q960 470 1020 520T1110 470" fill="none" stroke="#f1e6cf" stroke-width="2" stroke-dasharray="10 9"/>'
    inner += '<circle cx="1020" cy="520" r="9" fill="#b01e2f"/><circle cx="1020" cy="520" r="20" fill="none" stroke="#b01e2f" stroke-width="2" opacity=".6"/>'
    inner += f'<text x="890" y="598" font-family="PJ Serif" font-size="{M.fit(cases[2]["title"], "serif", 34, 240):g}" fill="#2a2420">{xesc(cases[2]["title"])}</text>' + (typed(890, 614, xesc(line(cases[2])), M.fit(line(cases[2]), "type", 11.5, 230), "#5e4033") if line(cases[2]) else "")
    s += card(870, 400, 250, 220, -2, inner, go="#case-003", label=f"Case 003: {cases[2]['title']}")
    # --- evidence slips: each leads to the ledger row it is about (the row whose kind, label, figures and note share the most words and numbers with the slip),
    #     or to the Evidence Room as a whole when nothing matches. Rows are numbered ev-1, ev-2 ... in the order of profile.json's ledger (gen.py).
    def _tok(text):
        t = re.sub(r"(?<=\d),(?=\d)", "", str(text).lower())
        return {w for w in re.findall(r"[a-z]{3,}|\d+", t)} - {"the", "and", "of", "on", "record", "open", "source"}

    def slip_target(l1, l2):
        want = _tok(l1 + " " + l2)
        best, at = 0, "#evidence"
        for i, r in enumerate(PF["ledger"]):
            have = _tok(" ".join(str(v) for v in r.values()))
            score = len(want & have)
            if score > best:
                best, at = score, f"#ev-{i + 1}"
        return at

    # --- evidence slips
    def slip(x, y, w, h, rot, l1, l2, big):
        i = typed(x + 14, y + 22, xesc(l1), M.fit(l1, "type", 12, w - 28), "#7a1f2b")
        i += f'<text x="{x+14}" y="{y+h-14}" font-family="PJ Type" font-size="{M.fit(l2, "type", big, w - 28):g}" fill="#2a2420">{xesc(l2)}</text>'
        return card(x, y, w, h, rot, i, go=slip_target(l1, l2), label=f"Evidence: {l1}")
    # four fixed places on the board, pinned in the order they appear in profile.json
    for (x, y, w, h, rot, big), sl in zip([(880, 66, 240, 84, 2.5, 30), (400, 46, 250, 70, -1.5, 22), (690, 56, 160, 70, 2, 15), (90, 292, 210, 74, 1.8, 24)],
                                          PF["tour"]["slips"]):
        s += slip(x, y, w, h, rot, sl["label"], sl["value"], big)
    # map card
    inner = '<rect x="906" y="196" width="198" height="104" fill="#e4dcc2"/>' + "".join(f'<path d="M906 {196+i*26}H1104M{906+i*50} 196V300" stroke="#b9ad8a" stroke-width="1"/>' for i in range(1, 4)) + '<path d="M906 280Q990 210 1050 250T1104 214" fill="none" stroke="#8aa59a" stroke-width="5"/><circle cx="1032" cy="248" r="7" fill="#b01e2f"/>' + typed(918, 292, xesc(PF["tour"]["city"]), M.fit(PF["tour"]["city"], "type", 11, 180), "#2a2420")
    s += card(896, 186, 218, 124, -2, inner)
    # notes in hand
    s += '<g transform="rotate(-6 520 640)"><rect x="470" y="590" width="110" height="96" fill="#f2d35e"/><text x="484" y="640" font-family="PJ Hand" font-size="28" fill="#5a3a10">motive?</text></g>'
    s += '<g transform="rotate(5 700 640)"><rect x="650" y="600" width="116" height="92" fill="#f19ab0"/><text x="662" y="650" font-family="PJ Hand" font-size="25" fill="#5a1a2a">tea, mostly</text></g>'
    s += f'<text x="372" y="214" font-family="PJ Hand" font-size="27" fill="#1f3f86" transform="rotate(-8 372 214)">{xesc(PF["tour"]["question"])}</text><path d="M380 224q40 20 70 40" fill="none" stroke="#1f3f86" stroke-width="3" stroke-linecap="round"/>'
    s += '<ellipse cx="1004" cy="108" rx="84" ry="38" fill="none" stroke="#b5242c" stroke-width="3" transform="rotate(-3 1004 108)"/>'
    # a doodle in red marker on the empty board below the third case: two dots and an arc, drawn as the threads finish
    s += ('<g transform="rotate(-7 868 664)"><g class="pin" style="--o:.66"><circle cx="852" cy="652" r="3.8" fill="#b5242c"/><circle cx="884" cy="651" r="3.8" fill="#b5242c"/></g>'
          '<path class="th" pathLength="1" d="M845 668Q850 690 868 691Q887 690 893 667" fill="none" stroke="#b5242c" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" style="--o:.7"/></g>')
    # threads (drawn last so they cross the cards). --o staggers the draw.
    thr = [((600, 244), (190, 70), -30, .00), ((600, 244), (200, 442), 40, .10), ((600, 244), (1000, 74), -40, .20), ((600, 244), (1000, 196), 30, .30),
           ((600, 244), (995, 412), 50, .40), ((600, 244), (525, 56), -10, .50), ((600, 244), (770, 62), -22, .58), ((600, 244), (196, 296), 20, .66)]
    for (a, b, sag, o) in thr:
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag
        d = f"M{a[0]} {a[1]}Q{n(mx)} {n(my)} {b[0]} {b[1]}"
        s += f'<path class="th" pathLength="1" d="{d}" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="3.4" transform="translate(1.6 2.6)" style="--o:{o}"/><path class="th" pathLength="1" d="{d}" fill="none" stroke="#d2273a" stroke-width="2.8" stroke-linecap="round" style="--o:{o}"/>'
        s += f'<g class="pin" style="--o:{o}"><circle cx="{b[0]+1.5}" cy="{b[1]+3}" r="7" fill="#000" opacity=".3"/><circle cx="{b[0]}" cy="{b[1]}" r="7" fill="#c9a85a"/><circle cx="{b[0]-2}" cy="{b[1]-2}" r="2.4" fill="#fff" opacity=".7"/></g>'
    s += '<g><circle cx="601.5" cy="247" r="9" fill="#000" opacity=".3"/><circle cx="600" cy="244" r="9" fill="#c9a85a"/><circle cx="597" cy="241" r="3" fill="#fff" opacity=".7"/></g>'
    s += f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="url(#tb-spot)"/>'
    return svg(W, H, s)


def extra_defs():
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
            '<linearGradient id="tw-fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset=".22" stop-color="#000" stop-opacity=".05"/><stop offset=".8" stop-color="#000" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>'
            '<linearGradient id="tf-win" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#bcd7ee" stop-opacity=".34"/><stop offset="1" stop-color="#bcd7ee" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="tf-far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset=".25" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="tb-spot" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#ffe9c0" stop-opacity=".22"/><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient>'
            '</defs></svg>')


# ------------------------------------------------------------------ the whole set, as HTML
def _bb(inner, w, h, x, z, y=None, cls="", ident="", zf=None, extra=""):
    top = FLOOR_Y - h if y is None else y
    xin = max(abs(x) - w / 2, 70)
    if zf is None:
        zf = max(150, min(560, PERSP * (1 - xin / 860)))
    idt = f' id="{ident}"' if ident else ""
    return (f'<div class="bb {cls}"{idt} data-z="{z}" data-zf="{int(zf)}" style="width:{w}px;height:{h}px;transform:translate3d({n(x-w/2)}px,{n(top)}px,{z}px)" {extra}>{inner}</div>')


def _pl(cls, inner, w, h, tf, extra="", lo=1, crop=None):
    """A plane of the set. GPU memory is the limit of this whole scene (a Retina screen rasters every layer at 2x2), so soft planes can be drawn at 1/lo of their
    size and scaled back up by one transform. The drawn size is always a whole number of pixels: the compositor drops tiles of layers with fractional sizes."""
    cw, ch = (crop[2], crop[3]) if crop else (w, h)
    if lo == 1 and not crop:
        return f'<div class="pl {cls}" style="width:{w}px;height:{h}px;transform:{tf}" {extra}>{inner}</div>'
    x0, y0 = (crop[0], crop[1]) if crop else (0, 0)
    W, H = math.ceil(cw / lo), math.ceil(ch / lo)
    sx, sy = cw / W, ch / H
    return (f'<div class="pl {cls}" style="width:{W}px;height:{H}px;transform:{tf} scale({sx:.5f},{sy:.5f});overflow:hidden" {extra}>'
            f'<div class="lo" style="width:{w}px;height:{h}px;transform:scale({1/sx:.5f},{1/sy:.5f}) translate({-x0}px,{-y0}px)">{inner}</div></div>')


def _slab_div(cls, sid, vx, vy, cw, ch, tf, lo, fixed, z0, z1, kind):
    """One slab: a box of whole pixels at 1/lo of the slab, a viewBox onto the shared source, and one transform that scales it back up.
    The film re-fits it (same maths, see fit() in tour.js) for the screen's density and memory."""
    W, H = math.ceil(cw / lo), math.ceil(ch / lo)
    sx, sy = cw / W, ch / H
    return (f'<div class="pl {cls} slab" data-z0="{z0:.0f}" data-z1="{z1:.0f}" data-k="{kind}" data-lo="{lo}" data-fx="{1 if fixed else 0}" data-cw="{cw}" data-ch="{ch}" data-tf="{tf}" '
            f'style="width:{W}px;height:{H}px;transform:{tf} scale({sx:.5f},{sy:.5f});overflow:hidden"><div class="lo" style="width:{cw}px;height:{ch}px;transform:scale({1 / sx:.5f},{1 / sy:.5f})">'
            f'<svg viewBox="{vx} {vy} {cw} {ch}" width="{cw}" height="{ch}" aria-hidden="true" focusable="false"><use href="#{sid}"/></svg></div></div>')


_SRC = []


def _src(sid, svgstr):
    """Big planes are drawn once, in a hidden <defs>, and cut into slabs that <use> it: no layer is ever larger than a screen, and the markup is not repeated."""
    m = re.match(r"<svg[^>]*>(.*)</svg>\s*$", svgstr, re.S)
    _SRC.append(f'<g id="{sid}">{m.group(1)}</g>')
    return sid


def _slab_svg(sid, x0, y0, cw, ch):
    return f'<svg viewBox="{x0} {y0} {cw} {ch}" width="{cw}" height="{ch}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false"><use href="#{sid}"/></svg>'


def _slabs(cls, sid, W, H, axis, n, mk_tf, lo, ov=3, x_off=0, y_off=0, span=None, zr=None, fixed=False, kind=''):
    """Cut a W x H plane into n slabs along `axis` ('x' or 'y'). mk_tf(a0) gives the slab's transform when its origin sits at a0 along the axis.
    zr(a0, a1) -> (zmin, zmax) in world z, used by the film to hide slabs that are behind the lens."""
    out = []
    total = (W if axis == "x" else H)
    lo_a, hi_a = span if span else (0, total)
    step = (hi_a - lo_a) / n
    for k in range(n):
        a0 = lo_a + k * step
        a1 = a0 + step + (ov if k < n - 1 else 0)
        if axis == "x":
            cw, ch, vx, vy = a1 - a0, H - y_off, a0, y_off
        else:
            cw, ch, vx, vy = W - x_off, a1 - a0, x_off, a0
        z0, z1 = zr(a0, a1) if zr else (-1e9, 1e9)
        out.append(_slab_div(cls, sid, round(vx, 2), round(vy, 2), round(cw, 2), round(ch, 2), mk_tf(a0), lo, fixed, z0, z1, kind))
    return out


# The window's own bars, redrawn over the sky so a lightning flash shows them as silhouettes (same place as in the wall: 88 across, 55% down)
SASH = '<svg class="sash" viewBox="0 0 176 392" aria-hidden="true"><path d="M88 0V392M0 215.6H176" stroke="#150d0a" stroke-width="6"/></svg>'


def storm_sky(i):
    """What a lightning strike does inside one arched window: a pale sky that is only lit in the upper half (the skyline stays dark against it) and a forked bolt.
    Both sit at opacity 0 until the film starts a strike."""
    rnd = random.Random(40 + i)
    x, y = 88 + rnd.randint(-22, 22), 4
    pts, branch = [(x, y)], None
    while y < 232:
        y += rnd.randint(16, 30)
        x += rnd.randint(-16, 16) + (4 if x < 70 else -4 if x > 106 else 0)
        pts.append((x, y))
        if branch is None and y > 70 and rnd.random() < .6:
            branch = len(pts) - 1
    d = "M" + "L".join(f"{a} {b}" for a, b in pts)
    if branch:
        bx, by = pts[branch]
        d += "M" + f"{bx} {by}" + "".join(f"L{bx + (k + 1) * rnd.choice([-1, 1]) * 9 + (k + 1) * (10 if bx < 88 else -10)} {by + (k + 1) * 20}" for k in range(3))
    bolt = (f'<svg class="bolt" viewBox="0 0 176 392" aria-hidden="true"><path d="{d}" fill="none" stroke="#bcd4ff" stroke-opacity=".42" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/></svg>')
    return f'<div class="lf">{bolt}</div>'


def rain_planes():
    out = []
    tile_html = rain_html()
    for i, z in enumerate([-330, -1050, -1850, -2650, -3250]):
        lx = Z_NEAR - z
        m = re.findall(r'<div class="rainwin"[^>]*>(.*?)</div></div>', tile_html, re.S)
        inner = f'<div class="rainwin" style="left:0;top:0;width:176px;height:392px">{storm_sky(i)}{m[i]}</div></div>{SASH}'
        out.append(_pl("pl-rain", inner, 176, 392, f"translate3d(-899px,{CEIL_Y+96}px,{Z_NEAR-(lx-88)}px) rotateY(90deg)", f'data-wz="{Z_NEAR-lx}"'))
    return out


# the people and furniture of the room: (drawing, x, z, class)
PLACE = [
    (cl_cabs, -350, -250, ""), (cl_plant, 345, -330, ""),
    (cl_analyst, -470, -540, "who-analyst"), (cl_phone, 470, -820, "who-phone"),
    (cl_cooler, 780, -980, ""), (cl_table, -520, -1540, "who-table"),
    (cl_coat, 335, -1130, ""), (cl_tech, 490, -1560, "who-tech"),
    (cl_reader, -480, -2000, "who-reader"), (cl_rolling, 470, -2330, "who-rolling"),
    (cl_map, -500, -2700, "who-map"), (cl_lean, 345, -3060, "who-lean"),
    (cl_plant, -330, -3260, ""), (cl_reader2, -690, -3440, "who-reader2"),
    (cl_couch, -385, -1010, "who-couch"), (cl_printer, 290, -1900, "who-printer"),
    (cl_chin, -300, -2350, "who-chin"),
]


def tour_html():
    PF = content.get()
    out = [A.defs(), extra_defs()]
    shell, props, front = [], [], []
    world = shell
    FL, CE, WL, WR, WB = _src("src-floor", floor()), _src("src-ceil", ceiling()), _src("src-wl", wall_left()), _src("src-wr", wall_right()), _src("src-wb", wall_back())
    world += _slabs("pl-floor", FL, 1800, 3700, "y", 12, lambda a0: f"translate3d(-900px,{FLOOR_Y}px,{Z_FAR + a0:.1f}px) rotateX(90deg)", 2.5, kind="f", zr=lambda a0, a1: (Z_FAR + a0, Z_FAR + a1))
    world += _slabs("pl-ceil", CE, 1800, 3700, "y", 10, lambda a0: f"translate3d(-900px,{CEIL_Y}px,{Z_FAR + a0:.1f}px) rotateX(90deg)", 3, kind="c", zr=lambda a0, a1: (Z_FAR + a0, Z_FAR + a1))
    world += _slabs("pl-wl", WL, 3700, 720, "x", 8, lambda a0: f"translate3d(-900px,{CEIL_Y}px,{Z_NEAR - a0:.1f}px) rotateY(90deg)", 1.6, kind="l", zr=lambda a0, a1: (Z_NEAR - a1, Z_NEAR - a0))
    world += _slabs("pl-wr", WR, 3700, 720, "x", 8, lambda a0: f"translate3d(900px,{CEIL_Y}px,{Z_FAR + a0:.1f}px) rotateY(-90deg)", 1.6, kind="r", zr=lambda a0, a1: (Z_FAR + a0, Z_FAR + a1))
    world.append(_slab_div("pl-wb", WB, 0, 0, 1800, 720, f"translate3d(-900px,{CEIL_Y}px,{Z_FAR}px)", 1.6, False, Z_FAR, Z_FAR, ""))
    world = front
    DW = _src("src-door", doorwall())
    CR = _src("src-corr", corridor_floor())
    # the doorway wall: only the 2200 x 960 that can ever be seen, in three columns
    world += _slabs("pl-door", DW, 3200, 1000, "x", 3, lambda a0: f"translate3d({-1600 + a0:.1f}px,-660px,{Z_NEAR}px)", 1.25, span=(500, 2700), y_off=40, fixed=True)
    world += _slabs("pl-corr", CR, 3200, 600, "x", 2, lambda a0: f"translate3d({-1600 + a0:.1f}px,{FLOOR_Y}px,{Z_NEAR}px) rotateX(90deg)", 1.5, span=(600, 2600))
    fx = ('<div class="dw-wash" style="left:200px;top:140px"></div><div class="dw-lamp" style="left:978px;top:384px"></div>'
          '<div class="dw-sc dw-sc1" style="left:330px;top:260px"></div><div class="dw-sc dw-sc2" style="left:1450px;top:260px"></div>')
    world.append(_pl("pl-dwfx", fx, 2200, 960, f"translate3d(-1100px,-660px,{Z_NEAR + 1}px)", lo=2.5))
    world = props
    # the doorway's reveal and the door itself live in the room, behind the wall plane, so nothing ever has to pass through the wall
    world.append(reveal_planes())
    leaf, lw, lh = door_leaf()
    leafb, _, _ = door_leaf(back=True)
    world.append(_pl("pl-leaf", leaf, lw, lh, f"translate3d({-DOOR_W//2+4}px,{DOOR_Y}px,{Z_NEAR-12}px)", 'id="leaf"'))
    world.append(_pl("pl-leaf pl-leafb", leafb, lw, lh, f"translate3d({-DOOR_W//2+4+lw}px,{DOOR_Y}px,{Z_NEAR-12}px) rotateY(180deg)", 'id="leafb"'))
    world += rain_planes()
    # the board, a little proud of the wall
    bsvg = board()
    world.append(_pl("pl-board", bsvg, 1200, 760, f"translate3d(-600px,-400px,{Z_FAR+12}px)", 'id="board" style="--k:0"'))
    # what she walks past on the way to the couch must stay solid until it has left the frame, not dissolve beside her
    KEEP = {cl_analyst: 820, cl_cooler: 820}
    for fn, x, z, cls in PLACE:
        s_, w, h = fn()
        world.append(_bb(s_, w, h, x, z, cls=cls, zf=KEEP.get(fn), ident="seat" if fn is cl_analyst else ""))
    # the one at the board
    s_, w, h = cl_lead()
    world.append(_bb(s_, w, h, 690, -3440, cls="who-lead", ident="lead", zf=420))
    # the monitor on its bracket, and the paper plane
    s_, w, h = cl_cctv()
    world.append(_bb(s_, w, h, -95, -2450, y=CEIL_Y, cls="who-cctv", zf=480))
    s_, w, h = cl_plane()
    world.append(_bb(s_, w, h, 0, -1650, y=-110, cls="who-plane", zf=420))
    # pendants
    for i, z in enumerate([-420, -1000, -1600, -2200, -2800, -3300]):
        s_, w, h = pendant()
        x = -230 if i % 2 == 0 else 230
        world.append(f'<div class="bb lamp" data-z="{z}" data-zf="420" style="width:{w}px;height:{h}px;transform:translate3d({n(x-w/2)}px,{CEIL_Y}px,{z}px)"><div class="sw" style="animation-delay:{-i*1.3}s">{s_}</div></div>')
    # motes
    rnd = random.Random(31)
    motes = []
    for _ in range(46):
        x, y, z = rnd.randint(-720, 720), rnd.randint(-360, 240), rnd.randint(-3300, 100)
        sz = rnd.choice([2, 2, 3, 3, 4])
        motes.append(f'<div class="mote" data-z="{z}" data-zf="500" style="transform:translate3d({x}px,{y}px,{z}px)"><i style="width:{sz}px;height:{sz}px;animation-duration:{rnd.randint(7,14)}s;animation-delay:{-rnd.randint(0,12)}s"></i></div>')
    props += motes

    titles = [c["title"] for c in PF["cases"]]
    transcript = ("A short film plays before the page. It is twenty to four in the morning in a case room. Agents work at their desks and talk about one file: "
                  f"{PF['tour']['summary']} "
                  "Someone lies on the couch with a teacup on his chest. Rain runs down the windows. "
                  f"The camera ends on a whiteboard with three cases pinned to it: {titles[0]}, {titles[1]}, and {titles[2]}.")
    transcript = xesc(transcript)
    # The title is the first thing in the page, and the shared drawings (about 150 KB) come after the film, so the first paint does not wait for them
    html = f"""
<section class="tour" id="tour" aria-label="Opening sequence: a walk through the case room">
  <div class="stage" id="stage" data-active="0">
    <div class="title" id="title">
      <p class="t-time">03:38 a.m. Case room 2.</p>
      <p class="t-line">The lights are still on.</p>
      <div class="t-cta"><button class="walk" id="walk" type="button">Walk in</button><span class="t-hint">or scroll</span></div>
    </div>
    <div class="vp" id="vp">
      <div class="cam" data-g="shell"><div class="rig"><div class="world" id="world-shell">{"".join(shell)}</div></div></div>
      <div class="cam" data-g="props"><div class="rig"><div class="world" id="world">{"".join(props)}</div></div></div>
      <div class="cam" data-g="front"><div class="rig"><div class="world" id="world-front">{"".join(front)}</div></div></div>
    </div>
    <div class="fx bloom" id="bloom"></div><div class="fx flash"></div><div class="fx vig"></div><div class="fx grain"></div>
    <div class="subs" id="subs" aria-hidden="true"><p class="sl"></p><p class="sl"></p></div>
    <div class="hud" id="hud">
      <p class="tc" id="tc" aria-hidden="true">03:38:00</p>
      <button class="hud-b" id="pause" type="button" hidden>Pause</button>
      <button class="hud-b" id="skip" type="button">Skip to the file</button>
    </div>
    <p class="vh">{transcript}</p>
  </div>
</section>""" + "".join(out) + f'<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>{"".join(_SRC)}</defs></svg>'
    return html