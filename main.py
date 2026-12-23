#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Deterministic programmatic illustration (PIL only, no network/random/time).
Writes a 1024x1024 PNG to /output/entry.png (and preview.png beside this
file when run locally with --preview).
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2                      # supersample factor for antialiasing
W = 1024
OUT = "/output/entry.png"

# palette
INK = (24, 28, 58)
SPACE_TOP = (10, 14, 46)
SPACE_BOT = (38, 28, 84)
ORANGE = (232, 138, 62)
ORANGE_D = (196, 102, 40)
CREAM = (255, 243, 222)
WHITE = (250, 251, 255)
SUIT_SH = (203, 214, 235)
RED = (214, 48, 49)
RED_D = (160, 32, 40)
NOODLE = (255, 205, 92)
NOODLE_D = (232, 164, 52)
BROTH = (245, 166, 66)
TEAL = (64, 196, 198)
PINK = (255, 150, 150)


def sc(v):
    return int(round(v * SS))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def bez(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def wave(x0, y0, x1, y1, amp, waves, n=90, phase=0.0):
    out = []
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    for i in range(n + 1):
        t = i / n
        off = math.sin(phase + t * waves * 2 * math.pi) * amp * math.sin(t * math.pi) ** 0.5
        out.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    return out


def thick(d, seq, color, width, outline=None, ow=None):
    if outline:
        d.line(pts(seq), fill=outline, width=sc(ow or width + 7), joint="curve")
    d.line(pts(seq), fill=color, width=sc(width), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=color)


def ell(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def rot_ell(base, cx, cy, rx, ry, angle, fill, outline=None, width=6):
    layer = Image.new("RGBA", (sc(rx * 2 + 30), sc(ry * 2 + 30)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(15, 15, rx * 2 + 15, ry * 2 + 15), fill=fill,
               outline=outline, width=sc(width) if outline else 1)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(layer, (sc(cx) - layer.width // 2, sc(cy) - layer.height // 2))


def font(size, bold=True):
    names = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, sc(size))
    return ImageFont.load_default()


def background(img):
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(W):
        t = y / W
        c = tuple(int(SPACE_TOP[i] + (SPACE_BOT[i] - SPACE_TOP[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=c + (255,), width=sc(1) + 1)
    # nebula washes
    neb = Image.new("RGBA", img.size, (0, 0, 0, 0))
    nd = ImageDraw.Draw(neb)
    for cx, cy, r, col in [(180, 150, 260, (90, 60, 180, 70)),
                           (880, 760, 300, (30, 130, 170, 60)),
                           (820, 140, 200, (190, 70, 140, 45)),
                           (120, 880, 240, (40, 90, 190, 55))]:
        ell(nd, cx, cy, r, r * 0.62, fill=col)
    img.alpha_composite(neb.filter(ImageFilter.GaussianBlur(sc(60))))
    d = ImageDraw.Draw(img, "RGBA")
    # deterministic stars
    for i in range(230):
        x = (math.sin(i * 127.1) * 43758.5453) % 1.0 * W
        y = (math.sin(i * 311.7) * 12543.123) % 1.0 * W
        r = 1.2 + (i % 5) * 0.55
        a = 110 + (i * 37) % 145
        ell(d, x, y, r, r, fill=(255, 255, 255, a))
        if i % 23 == 0:  # sparkle cross
            d.line(pts([(x - 11, y), (x + 11, y)]), fill=(255, 255, 255, 150), width=sc(2))
            d.line(pts([(x, y - 11), (x, y + 11)]), fill=(255, 255, 255, 150), width=sc(2))
    return d


def earth_window(d, img):
    # porthole top-right with Earth
    cx, cy, r = 838, 196, 138
    ell(d, cx, cy, r + 26, r + 26, fill=(58, 66, 96, 255), outline=INK, width=sc(7))
    ell(d, cx, cy, r + 12, r + 12, fill=(150, 164, 196, 255))
    # earth clipped-ish: ocean disc + land blobs kept inside by drawing order
    ell(d, cx, cy, r, r, fill=(52, 128, 214, 255))
    land = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(land)
    for bx, by, brx, bry, col in [(788, 142, 46, 30, (74, 190, 110, 255)),
                                  (762, 176, 30, 24, (84, 198, 116, 255)),
                                  (876, 226, 54, 36, (84, 198, 116, 255)),
                                  (842, 262, 34, 20, (240, 214, 130, 255)),
                                  (912, 132, 30, 22, (74, 190, 110, 255)),
                                  (792, 262, 22, 15, (74, 190, 110, 255))]:
        ell(ld, bx, by, brx, bry, fill=col)
    for bx, by, brx, bry in [(800, 190, 58, 15), (884, 168, 66, 16), (838, 282, 72, 15)]:
        ell(ld, bx, by, brx, bry, fill=(255, 255, 255, 205))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=255)
    img.paste(Image.composite(land, Image.new("RGBA", img.size, (0, 0, 0, 0)), mask),
              (0, 0), Image.composite(land, Image.new("RGBA", img.size, (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, cx, cy, r, r, outline=INK, width=sc(6))
    # rivets
    for k in range(8):
        a = k * math.pi / 4 + 0.39
        x, y = cx + math.cos(a) * (r + 19), cy + math.sin(a) * (r + 19)
        ell(d, x, y, 6, 6, fill=(220, 228, 245, 255), outline=INK, width=sc(2))
    # glass shine
    d.arc(box(cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18),
          start=115, end=205, fill=(255, 255, 255, 170), width=sc(10))
    return d


def droplet_planet(d, cx, cy, r, ring=True):
    if ring:
        d.arc(box(cx - r * 1.9, cy - r * 0.62, cx + r * 1.9, cy + r * 0.62),
              start=8, end=172, fill=NOODLE_D + (255,), width=sc(5))
    ell(d, cx, cy, r, r, fill=BROTH + (255,), outline=INK, width=sc(4))
    ell(d, cx - r * 0.34, cy - r * 0.38, r * 0.30, r * 0.20, fill=(255, 255, 255, 190))
    if ring:
        d.arc(box(cx - r * 1.9, cy - r * 0.62, cx + r * 1.9, cy + r * 0.62),
              start=188, end=352, fill=NOODLE + (255,), width=sc(6))


def bowl(d, img):
    cx, cy = 742, 742
    # floating shadow glow
    ell(d, cx, cy + 118, 190, 30, fill=(0, 0, 0, 70))
    # bowl body (half-disc via pieslice + rim)
    d.pieslice(box(cx - 205, cy - 205, cx + 205, cy + 205), start=0, end=180,
               fill=RED + (255,), outline=INK, width=sc(8))
    # foot
    d.rounded_rectangle(box(cx - 66, cy + 182, cx + 66, cy + 214), radius=sc(14),
                        fill=RED_D + (255,), outline=INK, width=sc(6))
    # pattern band: white dots + wave
    for i in range(-4, 5):
        x = cx + i * 42
        y = cy + 96 - abs(i) * 4
        ell(d, x, y, 9, 9, fill=(255, 255, 255, 235))
    d.arc(box(cx - 188, cy - 188, cx + 188, cy + 188), start=24, end=156,
          fill=(255, 255, 255, 120), width=sc(5))
    # broth surface
    ell(d, cx, cy, 205, 58, fill=BROTH + (255,), outline=INK, width=sc(8))
    ell(d, cx, cy, 178, 44, fill=(250, 188, 92, 255))
    # noodle swirls on surface
    for off, ph in [(-70, 0.0), (10, 1.6), (78, 3.1)]:
        seq = wave(cx + off - 62, cy + 4, cx + off + 62, cy - 6, 11, 2.2, phase=ph)
        thick(d, seq, NOODLE, 11)
    # egg half
    ell(d, cx - 118, cy - 12, 40, 27, fill=WHITE + (255,), outline=INK, width=sc(5))
    ell(d, cx - 118, cy - 14, 19, 15, fill=(255, 176, 32, 255), outline=INK, width=sc(3))
    # narutomaki
    ell(d, cx + 128, cy + 8, 34, 25, fill=(255, 248, 240, 255), outline=INK, width=sc(5))
    d.arc(box(cx + 128 - 19, cy + 8 - 14, cx + 128 + 19, cy + 8 + 14),
          start=20, end=330, fill=PINK + (255,), width=sc(7))
    d.arc(box(cx + 128 - 9, cy + 8 - 7, cx + 128 + 9, cy + 8 + 7),
          start=200, end=520, fill=PINK + (255,), width=sc(6))
    # green onions
    for gx, gy in [(cx - 30, cy - 26), (cx + 44, cy + 20), (cx - 62, cy + 24), (cx + 92, cy - 24)]:
        ell(d, gx, gy, 11, 8, fill=(72, 190, 96, 255), outline=INK, width=sc(3))
        ell(d, gx, gy, 5, 3.5, fill=(190, 240, 190, 255))
    # nori sheet sticking up
    d.polygon(pts([(cx - 204, cy - 14), (cx - 188, cy - 132), (cx - 112, cy - 112), (cx - 132, cy - 10)]),
              fill=(24, 64, 52, 255), outline=INK, width=sc(6))
    return cx, cy


def corgi(d, img):
    hx, hy = 408, 398          # helmet centre
    # ---- suit body (behind helmet lower half) ----
    d.rounded_rectangle(box(196, 612, 618, 1010), radius=sc(150),
                        fill=WHITE + (255,), outline=INK, width=sc(8))
    # belly shading + orange stripes
    d.rounded_rectangle(box(196, 612, 618, 1010), radius=sc(150), outline=SUIT_SH + (255,), width=sc(4))
    d.rectangle(box(196, 884, 618, 922), fill=ORANGE + (255,))
    d.line(pts([(196, 884), (618, 884)]), fill=INK, width=sc(5))
    d.line(pts([(196, 922), (618, 922)]), fill=INK, width=sc(5))
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.polygon(pts([(520, 640), (618, 680), (618, 1010), (500, 1010)]), fill=(150, 170, 210, 70))
    sd.polygon(pts([(196, 680), (262, 640), (300, 1010), (196, 1010)]), fill=(255, 255, 255, 60))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(196, 612, 618, 1010), radius=sc(150), fill=255)
    img.paste(Image.composite(shade, Image.new("RGBA", img.size, (0, 0, 0, 0)), mask),
              (0, 0), Image.composite(shade, Image.new("RGBA", img.size, (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(196, 612, 618, 1010), radius=sc(150), outline=INK, width=sc(8))
    d.rounded_rectangle(box(336, 888, 480, 918), radius=sc(8), fill=INK + (255,))
    d.text((sc(408), sc(903)), "CORGI-1", font=font(20), fill=(255, 255, 255, 255), anchor="mm")
    # chest control panel
    d.rounded_rectangle(box(300, 706, 462, 846), radius=sc(26),
                        fill=(38, 48, 92, 255), outline=INK, width=sc(6))
    for i, col in enumerate([(255, 92, 92), (255, 205, 92), (92, 230, 160)]):
        ell(d, 342 + i * 42, 744, 15, 15, fill=col + (255,), outline=INK, width=sc(3))
    d.rounded_rectangle(box(322, 782, 440, 820), radius=sc(10), fill=TEAL + (255,), outline=INK, width=sc(4))
    seq = wave(332, 801, 430, 801, 9, 2.0)
    d.line(pts(seq), fill=(10, 60, 70, 255), width=sc(4))
    # mission patch: tiny ramen bowl
    ell(d, 486, 752, 32, 32, fill=(255, 214, 92, 255), outline=INK, width=sc(5))
    d.pieslice(box(486 - 20, 752 - 14, 486 + 20, 752 + 25), start=0, end=180,
               fill=RED + (255,), outline=INK, width=sc(3))
    ell(d, 486, 752, 20, 6, fill=BROTH + (255,), outline=INK, width=sc(3))


    # ---- ears (inside helmet) ----
    for sgn, ang in [(-1, -18), (1, 18)]:
        ex = hx + sgn * 128
        d.polygon(pts([(ex - 62, hy - 96), (ex + sgn * 34, hy - 268), (ex + 78, hy - 84)]),
                  fill=ORANGE + (255,), outline=INK, width=sc(7))
        d.polygon(pts([(ex - 30, hy - 112), (ex + sgn * 26, hy - 222), (ex + 46, hy - 104)]),
                  fill=PINK + (255,))

    # ---- head ----
    ell(d, hx, hy + 6, 196, 178, fill=ORANGE + (255,), outline=INK, width=sc(8))
    # white blaze + muzzle
    d.polygon(pts([(hx - 58, hy - 150), (hx + 58, hy - 150), (hx + 96, hy + 62),
                   (hx + 60, hy + 168), (hx - 60, hy + 168), (hx - 96, hy + 62)]),
              fill=CREAM + (255,))
    ell(d, hx, hy + 104, 108, 78, fill=CREAM + (255,))
    # cheek fluff
    for sgn in (-1, 1):
        ell(d, hx + sgn * 168, hy + 92, 52, 66, fill=ORANGE + (255,))
        ell(d, hx + sgn * 152, hy + 124, 34, 36, fill=CREAM + (255,))
    # blush
    ell(d, hx - 138, hy + 66, 34, 20, fill=(255, 150, 140, 170))
    ell(d, hx + 138, hy + 66, 34, 20, fill=(255, 150, 140, 170))
    # eyes: happy, looking down-right at noodles
    for sgn in (-1, 1):
        ex = hx + sgn * 88
        ell(d, ex, hy - 18, 27, 34, fill=INK + (255,))
        ell(d, ex + 9, hy - 32, 10, 13, fill=(255, 255, 255, 255))
        ell(d, ex - 7, hy - 2, 5, 6, fill=(255, 255, 255, 220))
        d.arc(box(ex - 36, hy - 78, ex + 36, hy - 34), start=200, end=340,
              fill=INK + (255,), width=sc(8))   # brow
    # nose
    ell(d, hx, hy + 72, 34, 25, fill=INK + (255,))
    ell(d, hx - 11, hy + 62, 11, 7, fill=(255, 255, 255, 200))
    # slurping mouth: puckered O around the noodle
    ell(d, hx + 6, hy + 128, 30, 34, fill=(122, 44, 52, 255), outline=INK, width=sc(6))
    ell(d, hx + 6, hy + 140, 17, 18, fill=(232, 110, 120, 255))
    d.arc(box(hx - 62, hy + 84, hx + 2, hy + 140), start=20, end=150, fill=INK + (255,), width=sc(6))

    # ---- helmet glass (overlay so the alpha really blends) ----
    glass = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    ell(gd, hx, hy, 292, 292, fill=(170, 220, 255, 52))
    img.alpha_composite(glass)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, hx, hy, 292, 292, outline=(225, 240, 255, 255), width=sc(10))
    ell(d, hx, hy, 297, 297, outline=INK, width=sc(4))
    # collar ring
    d.rounded_rectangle(box(hx - 196, hy + 238, hx + 196, hy + 306), radius=sc(34),
                        fill=(150, 164, 196, 255), outline=INK, width=sc(7))
    for i in range(-3, 4):
        ell(d, hx + i * 52, hy + 272, 8, 8, fill=(230, 238, 250, 255), outline=INK, width=sc(2))
    # glass highlights
    d.arc(box(hx - 252, hy - 252, hx + 252, hy + 252), start=118, end=196,
          fill=(255, 255, 255, 215), width=sc(16))
    d.arc(box(hx - 252, hy - 252, hx + 252, hy + 252), start=205, end=232,
          fill=(255, 255, 255, 130), width=sc(9))
    return hx, hy


def main():
    img = Image.new("RGBA", (sc(W), sc(W)), SPACE_TOP + (255,))
    d = background(img)
    d = earth_window(d, img)
    d = ImageDraw.Draw(img, "RGBA")

    # distant floating chopstick + stray noodle, top-left
    thick(d, wave(60, 300, 210, 238, 16, 2.4), NOODLE, 10, outline=INK, ow=16)

    hx, hy = corgi(d, img)
    d = ImageDraw.Draw(img, "RGBA")

    # left paw floating outside the helmet (drawn over suit, clear of glass)
    thick(d, bez((262, 716), (150, 690), (92, 600), (88, 492)), WHITE, 84, outline=INK, ow=96)
    ell(d, 90, 466, 50, 56, fill=ORANGE + (255,), outline=INK, width=sc(7))
    for dx in (-28, 0, 28):
        d.line(pts([(90 + dx, 428), (90 + dx, 456)]), fill=INK, width=sc(5))
    ell(d, 90, 490, 23, 17, fill=CREAM + (255,))

    # right arm reaching up-right to the chopsticks (behind the bowl)
    thick(d, bez((566, 736), (676, 668), (742, 576), (764, 486)), WHITE, 82, outline=INK, ow=94)
    # chopsticks from paw down into bowl
    thick(d, [(748, 448), (700, 706)], (146, 92, 52), 13, outline=INK, ow=19)
    thick(d, [(784, 442), (788, 708)], (146, 92, 52), 13, outline=INK, ow=19)
    ell(d, 768, 462, 48, 52, fill=ORANGE + (255,), outline=INK, width=sc(7))
    for dx in (-25, 1, 26):
        d.line(pts([(768 + dx, 428), (768 + dx, 454)]), fill=INK, width=sc(5))
    ell(d, 768, 486, 22, 16, fill=CREAM + (255,))

    bx, by = bowl(d, img)
    d = ImageDraw.Draw(img, "RGBA")

    # lifted noodle bundle hanging from chopsticks
    for i, ph in enumerate([0.0, 1.3, 2.6, 3.9]):
        x0 = 690 + i * 20
        seq = wave(x0, 560 + (i % 2) * 26, bx - 30 + i * 26, by - 26, 17, 2.6, phase=ph)
        thick(d, seq, NOODLE, 12, outline=NOODLE_D, ow=17)

    # THE slurp strand: bowl -> wavy zero-g loop -> ramen port -> mouth
    mouth = (hx + 6, hy + 128)
    port = (hx + 262, hy + 128)          # on helmet glass, right side
    seq = wave(bx - 148, by - 30, port[0] + 14, port[1] + 28, 27, 3.0, phase=0.6)
    thick(d, seq, NOODLE, 15, outline=INK, ow=22)
    seq2 = wave(port[0] - 8, port[1], mouth[0] + 22, mouth[1], 13, 1.8, phase=2.0)
    thick(d, seq2, NOODLE, 14, outline=NOODLE_D, ow=19)
    # ramen port hatch on the glass
    ell(d, port[0], port[1], 34, 34, fill=(255, 214, 92, 255), outline=INK, width=sc(6))
    ell(d, port[0], port[1], 19, 19, fill=(38, 48, 92, 255), outline=INK, width=sc(4))
    for k in range(6):
        a = k * math.pi / 3
        ell(d, port[0] + math.cos(a) * 27, port[1] + math.sin(a) * 27, 4, 4, fill=INK + (255,))
    d.text((sc(port[0] - 6), sc(port[1] - 58)), "RAMEN PORT", font=font(21),
           fill=(255, 255, 255, 255), anchor="mm", stroke_width=sc(4), stroke_fill=INK)


    # broth droplet planets orbiting
    droplet_planet(d, 104, 812, 28)
    droplet_planet(d, 916, 520, 24)
    droplet_planet(d, 922, 888, 30)
    droplet_planet(d, 96, 118, 20, ring=False)
    droplet_planet(d, 636, 118, 17, ring=False)
    # orbit trails
    d.arc(box(24, 728, 268, 916), start=200, end=330, fill=(255, 255, 255, 110), width=sc(3))
    d.arc(box(790, 440, 1010, 610), start=160, end=300, fill=(255, 255, 255, 110), width=sc(3))


    # slurp motion lines near mouth
    for i, (x0, y0, x1, y1) in enumerate([(560, 470, 606, 492), (566, 530, 614, 530), (556, 588, 602, 570)]):
        d.line(pts([(x0, y0), (x1, y1)]), fill=(255, 255, 255, 190), width=sc(7))

    out = img.convert("RGB").resize((W, W), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT, "PNG")
    os.chmod(OUT, 0o644)
    if "--preview" in sys.argv:
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview.png")
        out.save(here, "PNG")
    print(f"wrote {OUT} {out.width}x{out.height}")


if __name__ == "__main__":
    main()
