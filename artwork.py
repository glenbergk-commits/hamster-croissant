#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Painter for "Hamster vs. Croissant: The Wordless Rescue".

The whole scene is drawn with Pillow from fixed coordinates:
a tiny determined hamster, leaning hard into a rope, drags a
giant croissant across a cozy kitchen counter toward its little
crate home, leaving a buttery trail of crumbs behind it.  No
words anywhere -- the strain, the scale gap and the trail tell
the story.

The scene is painted at twice its final size and downscaled
once, which keeps the edges smooth.  Translucent work (window
light, soft shadows, pastry highlights, the doorway glow) is
painted on its own layers and composited, so it blends instead
of overwriting.  Every coordinate and every pseudo-random crumb
comes from a fixed seed, so each run writes a byte-identical
PNG.
"""

import random
import sys

from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersampling factor
W = 1024 * SS               # working width
H = 1024 * SS               # working height


def s(v):
    """Scale a final-size coordinate to the working size."""
    return int(round(v * SS))


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([s(cx - rx), s(cy - ry), s(cx + rx), s(cy + ry)], **kw)


def line(d, pts, **kw):
    d.line([(s(x), s(y)) for x, y in pts], **kw)


# ---------------------------------------------------------------- palette
WALL = (243, 227, 192)
GROUT = (224, 198, 152)
FRAME = (122, 79, 40)
GLASS = (255, 233, 176)
COUNTER = (179, 124, 68)
COUNTER_LINE = (150, 101, 53)
FRONT = (138, 90, 43)
FRONT_LINE = (112, 70, 32)
BASKET = (198, 152, 94)
BASKET_DARK = (160, 116, 60)
CLOTH = (247, 237, 216)
CLOTH_STRIPE = (214, 92, 60)
CRUST = (222, 154, 68)
CRUST_SHADE = (178, 105, 34)
CRUST_DEEP = (133, 76, 18)
CRUST_HI = (250, 208, 130)
FUR = (238, 172, 92)
FUR_LIGHT = (255, 244, 224)
EAR_PINK = (242, 160, 160)
NOSE = (232, 112, 112)
DARK = (74, 46, 26)
ROPE = (164, 118, 72)
ROPE_DARK = (128, 88, 46)
CRATE = (156, 107, 63)
CRATE_DARK = (120, 78, 40)
DOOR = (66, 42, 20)
BOWL = (116, 168, 196)
BOWL_DARK = (84, 132, 160)
SWEAT = (158, 210, 235)


# ---------------------------------------------------------------- helpers
def soft_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def croissant_segment(base, cx, cy, r):
    """One plump segment of the croissant, with its shade."""
    d = ImageDraw.Draw(base)
    ellipse(d, cx, cy, r + 4, r + 4, fill=CRUST_DEEP)
    ellipse(d, cx, cy, r, r, fill=CRUST)
    # baked shade pooled at the bottom of the segment, clipped to
    # the segment's own circle by way of a small masked tile
    pad = r + 6
    tile = Image.new("RGBA", (s(2 * pad), s(2 * pad)), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([s(pad - r * 0.9), s(pad + r * 0.42), s(pad + r * 0.9),
                s(pad + r * 1.3)], fill=CRUST_SHADE + (96,))
    mask = Image.new("L", tile.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([s(pad - r), s(pad - r), s(pad + r), s(pad + r)], fill=255)
    tile.putalpha(Image.composite(tile.getchannel("A"),
                                  Image.new("L", tile.size, 0), mask))
    base.alpha_composite(tile, (s(cx - pad), s(cy - pad)))
    # one ridge line curving across the segment
    d = ImageDraw.Draw(base)
    f = 0.62
    d.arc([s(cx - r * f), s(cy - r * f), s(cx + r * f), s(cy + r * f)],
          start=205, end=335, fill=CRUST_SHADE, width=s(4))


def draw_croissant(base, glow):
    gd = ImageDraw.Draw(glow)
    # segments from the tips inward, so the plump centre overlaps
    segs = [
        (105, 622, 30), (608, 626, 30),
        (150, 588, 46), (578, 594, 46),
        (205, 555, 62), (538, 563, 62),
        (262, 531, 78), (488, 539, 78),
        (318, 517, 92), (432, 521, 92),
        (375, 513, 100),
    ]
    for cx, cy, r in segs:
        croissant_segment(base, cx, cy, r)
        # buttery highlight on top of each segment
        ellipse(gd, cx - r * 0.18, cy - r * 0.52, r * 0.5, r * 0.2,
                fill=(252, 214, 138, 80))


def draw_hamster():
    """The hamster on its own layer, rotated into its heave."""
    layer = soft_layer()
    d = ImageDraw.Draw(layer)
    # tail
    ellipse(d, 668, 664, 13, 13, fill=FUR_LIGHT)
    # body, low and stretched
    ellipse(d, 745, 636, 80, 58, fill=FUR)
    ellipse(d, 736, 656, 62, 40, fill=FUR_LIGHT)
    # hind thigh
    ellipse(d, 700, 664, 26, 30, fill=FUR)
    # head
    ellipse(d, 806, 600, 52, 48, fill=FUR)
    ellipse(d, 822, 622, 34, 28, fill=FUR_LIGHT)
    # cheek pouch, stuffed from the trip already
    ellipse(d, 830, 630, 30, 22, fill=(255, 250, 236))
    # ears
    ellipse(d, 760, 560, 12, 12, fill=FUR)
    ellipse(d, 784, 550, 17, 17, fill=FUR)
    ellipse(d, 784, 550, 9, 9, fill=EAR_PINK)
    # determined brow and eye
    line(d, [(810, 572), (840, 583)], fill=DARK, width=s(6))
    ellipse(d, 826, 594, 6, 8, fill=DARK)
    ellipse(d, 828, 590, 2, 3, fill=(255, 255, 255))
    # nose, mouth, whiskers
    ellipse(d, 856, 614, 7, 5, fill=NOSE)
    d.arc(box(838, 616, 858, 634), start=20, end=110, fill=DARK, width=s(3))
    for dy in (-6, 0, 6):
        line(d, [(850, 620 + dy), (884, 614 + dy * 2)], fill=(200, 170, 140),
             width=s(2))
    # front paws gripping the rope
    ellipse(d, 700, 620, 13, 10, fill=FUR_LIGHT)
    ellipse(d, 716, 642, 12, 9, fill=FUR_LIGHT)
    line(d, [(694, 614), (690, 606)], fill=DARK, width=s(2))
    line(d, [(706, 630), (702, 622)], fill=DARK, width=s(2))
    # lean the whole hamster forward into the pull
    return layer.rotate(-12, resample=Image.BICUBIC,
                        center=(s(745), s(636)))


def draw_scene():
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img)

    # --- wall tiles
    for x in range(0, 1025, 128):
        line(d, [(x, 0), (x, 478)], fill=GROUT, width=s(3))
    for y in (0, 128, 256, 384, 478):
        line(d, [(0, y), (1024, y)], fill=GROUT, width=s(3))

    # --- window with morning light
    d.rectangle(box(398, 46, 662, 322), fill=FRAME)
    d.rectangle(box(414, 62, 646, 306), fill=GLASS)
    ellipse(d, 596, 108, 34, 34, fill=(255, 248, 205))
    line(d, [(530, 62), (530, 306)], fill=FRAME, width=s(10))
    line(d, [(414, 184), (646, 184)], fill=FRAME, width=s(10))

    glow = soft_layer()
    gd = ImageDraw.Draw(glow)
    ellipse(gd, 596, 108, 74, 74, fill=(255, 240, 180, 60))
    img = Image.alpha_composite(img.convert("RGBA"),
                                glow.filter(ImageFilter.GaussianBlur(s(20))))

    d = ImageDraw.Draw(img)
    # --- counter: top surface, then front face
    d.rectangle(box(0, 478, 1024, 884), fill=COUNTER)
    for y in (746, 836):
        line(d, [(0, y), (1024, y)], fill=COUNTER_LINE, width=s(3))
    d.rectangle(box(0, 884, 1024, 1024), fill=FRONT)
    for x in range(64, 1025, 128):
        line(d, [(x, 884), (x, 1024)], fill=FRONT_LINE, width=s(3))

    # --- soft shadows under everything heavy
    sh = soft_layer()
    sd = ImageDraw.Draw(sh)
    ellipse(sd, 356, 700, 252, 20, fill=(60, 34, 8, 96))
    ellipse(sd, 748, 722, 92, 13, fill=(60, 34, 8, 100))
    ellipse(sd, 150, 660, 94, 12, fill=(60, 34, 8, 84))
    ellipse(sd, 954, 726, 66, 11, fill=(60, 34, 8, 84))
    img = Image.alpha_composite(
        img, sh.filter(ImageFilter.GaussianBlur(s(5))))
    d = ImageDraw.Draw(img)

    # --- the drag trail: a buttery sheen and a line of crumbs
    trail = soft_layer()
    td = ImageDraw.Draw(trail)
    td.polygon([(s(96), s(696)), (s(636), s(696)), (s(636), s(726)),
                (s(96), s(726))], fill=(248, 218, 146, 96))
    img = Image.alpha_composite(
        img, trail.filter(ImageFilter.GaussianBlur(s(5))))
    d = ImageDraw.Draw(img)
    rng = random.Random(7)
    for _ in range(46):
        cx = rng.uniform(110, 630)
        cy = rng.uniform(702, 724) + rng.uniform(-4, 4)
        r = rng.uniform(2.4, 5.4)
        ellipse(d, cx, cy, r, r * 0.7,
                fill=CRUST_SHADE if rng.random() < 0.55 else CRUST_DEEP)

    # --- the bakery basket the croissant was stolen from
    # two rolls peeking over the rim, drawn first so the rim covers
    # their bottoms
    ellipse(d, 122, 452, 30, 25, fill=CRUST, outline=CRUST_DEEP, width=s(3))
    ellipse(d, 182, 456, 24, 20, fill=CRUST_SHADE, outline=CRUST_DEEP,
            width=s(3))
    d.polygon([(s(58), s(478)), (s(244), s(478)), (s(222), s(656)),
               (s(80), s(656))], fill=BASKET)
    for y in (516, 556, 596, 632):
        lx = 58 + (y - 478) * 22 / 178
        rx = 244 - (y - 478) * 22 / 178
        line(d, [(lx + 4, y), (rx - 4, y)], fill=BASKET_DARK, width=s(4))
    ellipse(d, 150, 470, 96, 22, fill=BASKET_DARK)
    ellipse(d, 150, 466, 92, 19, fill=BASKET)
    # draped cloth over the left side of the rim
    d.polygon([(s(64), s(452)), (s(128), s(452)), (s(120), s(542)),
               (s(72), s(530))], fill=CLOTH)
    line(d, [(68, 486), (124, 486)], fill=CLOTH_STRIPE, width=s(6))
    line(d, [(70, 512), (122, 512)], fill=CLOTH_STRIPE, width=s(6))

    # --- home: a little crate house with a round door, and a bowl
    d.rectangle(box(890, 516, 1020, 726), fill=CRATE)
    for x in (924, 956, 988):
        line(d, [(x, 516), (x, 726)], fill=CRATE_DARK, width=s(4))
    line(d, [(890, 516), (1020, 516)], fill=CRATE_DARK, width=s(8))
    ellipse(d, 955, 646, 47, 52, fill=DOOR)
    ellipse(d, 955, 646, 38, 43, fill=(122, 82, 38))
    # the waiting bowl in front of home
    d.polygon([(s(806), s(706)), (s(872), s(706)), (s(862), s(736)),
               (s(816), s(736))], fill=BOWL)
    ellipse(d, 839, 706, 33, 8, fill=BOWL_DARK)
    ellipse(d, 839, 705, 27, 6, fill=(214, 234, 244))

    # warm light spilling from the doorway
    glow2 = soft_layer()
    g2 = ImageDraw.Draw(glow2)
    ellipse(g2, 955, 650, 60, 62, fill=(255, 214, 130, 66))
    img = Image.alpha_composite(
        img, glow2.filter(ImageFilter.GaussianBlur(s(14))))
    d = ImageDraw.Draw(img)

    # --- the giant croissant and its buttery glow
    glow3 = soft_layer()
    draw_croissant(img, glow3)
    img = Image.alpha_composite(
        img, glow3.filter(ImageFilter.GaussianBlur(s(3))))
    d = ImageDraw.Draw(img)

    # --- the hamster, leaning in
    img = Image.alpha_composite(img, draw_hamster())
    d = ImageDraw.Draw(img)

    # planted hind foot, drawn on the scene so it stays grounded
    # under the rotated body
    ellipse(d, 678, 700, 30, 11, fill=FUR)
    line(d, [(660, 694), (654, 700)], fill=DARK, width=s(2))
    line(d, [(666, 706), (660, 710)], fill=DARK, width=s(2))

    # --- the rope, taut from croissant tip to hamster paws, drawn
    # last so it lands exactly on the rotated paws; a wrap band
    # ties it around the tip
    d.arc(box(578, 596, 638, 656), start=95, end=265, fill=ROPE_DARK,
          width=s(9))
    d.arc(box(582, 600, 634, 652), start=95, end=265, fill=ROPE,
          width=s(6))
    line(d, [(606, 612), (634, 619), (674, 616)], fill=ROPE_DARK,
         width=s(14))
    line(d, [(606, 610), (634, 617), (674, 614)], fill=ROPE, width=s(9))
    for x, y in ((622, 618), (648, 620), (664, 618)):
        line(d, [(x - 4, y - 6), (x + 4, y + 6)], fill=ROPE_DARK, width=s(2))

    # --- sweat drops: effort, wordlessly
    for cx, cy, r in ((864, 532, 10), (890, 570, 7)):
        d.polygon([(s(cx), s(cy - r * 1.7)), (s(cx - r * 0.8), s(cy)),
                   (s(cx + r * 0.8), s(cy))], fill=SWEAT)
        ellipse(d, cx, cy, r * 0.8, r, fill=SWEAT)

    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    draw_scene().save(out, "PNG")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
