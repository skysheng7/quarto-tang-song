"""Song artwork: a moon gate, misty hills, a lone boat, plum blossom, a waterside pavilion.

Song taste is quieter than Tang: few elements, soft washes and a lot of empty space.
"""

import math
import random

from drawing import (
    BANNER_HEIGHT, BANNER_WIDTH, HEIGHT, WIDTH, Part, blossom_petal, flat_parts, num, pavilion, smooth, stamens, svg, tapered,
)
from relief import Relief, noise

GATE = (1190, 440)
OUTER, INNER = 338, 296
TITLE_PLACE = (0.88, 192, 40)  # scale, x, y: keeps the gate clear of the title text


# Misty hills: each range fades into the mist at its foot

def jagged(points, seed, rough=5, step=14):
    """Add small irregular steps to a ridge line."""
    rng = random.Random(seed)
    line = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        count = max(1, round((x1 - x0) / step))
        for i in range(count):
            t = i / count
            ease = t * t * (3 - 2 * t)
            line.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * ease + rng.uniform(-rough, rough)))
    return [*line, points[-1]]


def mountain(ridge, foot):
    return f"{smooth(ridge)}V{foot}H{num(ridge[0][0])}Z"


def fade(name, color, top, foot):
    return (
        f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{foot}">'
        f'<stop offset="0" stop-color="{color}"/><stop offset=".45" stop-color="{color}" stop-opacity=".8"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
    )


GATE_HILLS = [  # ridge, color, top, foot
    (jagged([(880, 520), (960, 430), (1030, 395), (1090, 440), (1160, 345), (1215, 300), (1270, 372),
             (1340, 410), (1400, 370), (1500, 470)], 1, 4), "{{mist-1}}", 300, 560),
    (jagged([(880, 470), (930, 440), (985, 480), (1050, 520), (1130, 545), (1220, 500), (1300, 455),
             (1360, 425), (1410, 460), (1500, 440)], 2, 4), "{{mist-2}}", 425, 610),
    (jagged([(880, 560), (940, 535), (1000, 570), (1070, 604), (1120, 616)], 3, 3), "{{mist-3}}", 535, 640),
]
SECTION_HILLS = [
    (jagged([(470, 725), (580, 690), (700, 620), (800, 560), (880, 590), (980, 470), (1050, 420), (1120, 490),
             (1220, 530), (1320, 440), (1400, 400), (1480, 470), (1620, 420)], 4, 5), "{{sec-hill-2}}", 400, 720),
    (jagged([(330, 765), (440, 742), (560, 700), (680, 650), (770, 680), (900, 640), (1010, 670), (1180, 640),
             (1330, 590), (1450, 560), (1620, 610)], 5, 4), "{{sec-hill-3}}", 560, 760),
]


def ripples(spots, seed=5):
    """Short curved strokes on still water; spots are (x, y, width)."""
    rng = random.Random(seed)
    return "".join(
        f"M{num(x)} {num(y)}q{num(w / 4)} {num(rng.uniform(-4, -2))} {num(w / 2)} 0t{num(w / 2)} 0"
        for x, y, w in spots
    )


GATE_WATER = ripples([(960, 655, 110), (1105, 668, 70), (1265, 648, 120), (1010, 690, 160), (1240, 694, 130), (1090, 715, 150)])
SECTION_WATER = ripples([
    (560, 790, 150), (760, 776, 90), (640, 826, 220), (900, 812, 130), (1090, 786, 170), (1330, 778, 120), (1490, 796, 110),
    (1010, 842, 240), (1320, 830, 200), (760, 866, 200), (1180, 876, 180), (1440, 868, 150),
])


def boat():
    """A small boat with a woven awning, about 120 wide, floating at y = 0."""
    return [
        Part("M-62 -11C-40 2 40 2 66 -15C52 8 34 12 0 12C-34 12 -50 6 -62 -11Z", "branch", 12, 5),
        Part("M-24 -4C-24 -32 24 -34 26 -5Z", "blossom-deep", 15, 7),
        Part("M-14 -5C-14 -26 -8 -29 -3 -30M0 -4V-31M13 -5C13 -26 9 -28 4 -30", "branch", 3, line=1.8),
        Part("M44 -9L58 -48", "branch", 5, line=2.4),
    ]


# Plum branches: (points, start width, end width), thickest first

TITLE_BRANCHES = [
    ([(1625, 60), (1530, 128), (1440, 146), (1350, 212), (1240, 222), (1140, 282), (1040, 288), (960, 326)], 30, 4),
    ([(1440, 148), (1390, 110), (1330, 98), (1270, 52)], 13, 3),
    ([(1350, 210), (1322, 270), (1262, 306), (1236, 352)], 12, 3),
    ([(1240, 222), (1190, 180), (1120, 172), (1066, 130)], 11, 2.6),
    ([(1140, 280), (1110, 332), (1060, 362)], 8, 2.4),
    ([(1540, 122), (1530, 210), (1480, 268), (1470, 330)], 13, 3),
    ([(1330, 98), (1300, 120), (1262, 122)], 6, 2.4),
    ([(1040, 288), (1000, 262), (962, 262)], 6, 2.2),
]
TITLE_FLOWERS = [  # x, y, size, turn, squash
    (1270, 52, 24, 10, 1), (1332, 92, 30, 40, 0.9), (1398, 112, 22, 5, 1), (1262, 122, 19, 20, 0.8),
    (1066, 128, 24, 30, 1), (1122, 168, 30, 0, 0.92), (1190, 184, 21, 50, 1),
    (1352, 218, 34, 15, 1), (1296, 208, 22, 45, 0.85), (1236, 354, 25, 12, 0.9), (1264, 300, 29, 33, 1),
    (1142, 288, 32, 22, 0.95), (1060, 364, 23, 8, 1), (1036, 282, 25, 55, 0.9), (956, 328, 22, 25, 1),
    (1470, 334, 26, 18, 1), (1484, 262, 32, 48, 0.9), (1532, 200, 24, 5, 1), (1452, 140, 27, 30, 1),
]
TITLE_BUDS = [
    (1220, 172, 7), (1096, 146, 6), (1302, 64, 7), (1000, 260, 6), (962, 260, 7), (1012, 304, 6), (1238, 322, 6),
    (1090, 346, 6), (1186, 250, 7), (1510, 240, 7), (1404, 172, 8), (1368, 98, 6),
]
CORNER_BRANCHES = [
    ([(306, 6), (250, 30), (196, 34), (140, 62), (84, 60)], 11, 2),
    ([(252, 28), (240, 62), (208, 92)], 6, 1.8),
    ([(196, 34), (160, 18), (128, 20)], 5, 1.6),
]
CORNER_FLOWERS = [
    (248, 32, 21, 10, 1), (206, 92, 17, 30, 1), (190, 38, 16, 50, 0.9), (138, 62, 18, 5, 0.95), (126, 20, 14, 25, 1),
    (284, 22, 16, 40, 1),
]
CORNER_BUDS = [(82, 60, 5), (108, 64, 4), (228, 74, 4.5), (162, 16, 4)]


def branch_shapes(branches):
    return [tapered(points, start, end, wobble=0.16, seed=i) for i, (points, start, end) in enumerate(branches)]


def petal_place(x, y, turn, squash, i):
    return f'transform="translate({x} {y}) rotate({turn}) scale(1 {squash}) rotate({72 * i})"'


def flat_blossom(branches, flowers, buds):
    drawing = f'<path d="{"".join(branch_shapes(branches))}" fill="{{{{branch}}}}"/>'
    for x, y, r in buds:
        drawing += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{{{{blossom-deep}}}}"/>'
    for x, y, size, turn, squash in flowers:
        petals = "".join(f'<path {petal_place(x, y, turn, squash, i)} d="{blossom_petal(size)}"/>' for i in range(5))
        lines, dots = stamens(size, turn)
        drawing += (
            f'<g fill="{{{{blossom}}}}" stroke="{{{{blossom-deep}}}}" stroke-width="1.2">{petals}</g>'
            f'<g transform="translate({x} {y})" fill="none" stroke-linecap="round">'
            f'<path d="{lines}" stroke="{{{{branch}}}}" stroke-width=".9"/>'
            f'<path d="{dots}" stroke="{{{{gold}}}}" stroke-width="{num(size * 0.14)}"/></g>'
        )
    return drawing


def relief_blossom(relief, branches, flowers, buds, z):
    bark = noise(relief.surface.shape, 10, 9, stretch=(1, 2)) * 1.6
    for shape, (_, start, _) in reversed(list(zip(branch_shapes(branches), branches))):
        relief.add(f'<path d="{shape}"/>', "{{branch}}", z=z + start * 0.35, edge=max(start / 2, 2), texture=bark)
    for x, y, r in buds:
        relief.add(f'<circle cx="{x}" cy="{y}" r="{r}"/>', "{{blossom-deep}}", z=z + 11, edge=r)
    for x, y, size, turn, squash in flowers:
        def cup(px, py, x=x, y=y, size=size):
            return z + 13 + 9 * (((px - x) ** 2 + (py - y) ** 2) ** 0.5 / size).clip(0, 1) ** 1.6
        for i in (0, 2, 4, 1, 3):
            relief.add(
                f'<path {petal_place(x, y, turn, squash, i)} d="{blossom_petal(size)}"/>',
                "{{blossom}}", z=cup, edge=size * 0.16, dome=2,
            )
        place = f'transform="translate({x} {y})"'
        relief.add(f'<circle {place} r="{num(size * 0.2)}"/>', "{{blossom-deep}}", z=z + 17, edge=size * 0.2)
        lines, dots = stamens(size, turn)
        relief.add(f'<path {place} d="{lines}"/>', "{{gold}}", rise=2, line=1.4, edge=0.7)
        relief.add(f'<path {place} d="{dots}"/>', "{{gold}}", rise=4, line=round(size * 0.16, 1), edge=size * 0.08)


# Willow: strands hanging from the top edge, with narrow leaves

def willow():
    rng = random.Random(11)
    strands, leaves = "", ""
    for i in range(13):
        x, length = 1385 + i * 18 + rng.uniform(-6, 6), rng.uniform(150, 330) + i * 6
        sway = rng.uniform(-34, -12)
        points = [(x + sway * (t / 6) ** 1.7, -10 + length * t / 6) for t in range(7)]
        strands += smooth(points)
        steps = int(length / 15)
        for k in range(2, steps + 1):
            t = k / steps
            px, py = x + sway * t ** 1.7, -10 + length * t
            side = 1 if k % 2 else -1
            size = rng.uniform(15, 23) * (1.1 - 0.4 * t)
            dx, dy = side * size * 0.42, size
            leaves += (
                f"M{num(px)} {num(py)}q{num(dx * 0.95)} {num(dy * 0.3)} {num(dx)} {num(dy)}"
                f"q{num(-dx * 0.75)} {num(-dy * 0.35)} {num(-dx)} {num(-dy)}Z"
            )
    return strands, leaves


# Flat drawings

def clip_circle(radius):
    return f'<clipPath id="gate"><circle cx="{GATE[0]}" cy="{GATE[1]}" r="{radius}"/></clipPath>'


def circle(radius, attributes=""):
    return f'<circle cx="{GATE[0]}" cy="{GATE[1]}" r="{radius}" {attributes}/>'


BANNER = (BANNER_WIDTH, BANNER_HEIGHT, (1, 2400, -40))


def title_scene(width, height, place):
    defs = clip_circle(INNER) + "".join(fade(f"m{i}", c, t, f) for i, (_, c, t, f) in enumerate(GATE_HILLS))
    hills = "".join(
        f'<path d="{mountain(ridge, foot)}" fill="url(#m{i})"/>'
        f'<path d="{smooth(ridge)}" fill="none" stroke="{{{{branch}}}}" stroke-opacity=".28" stroke-width="1.3"/>'
        for i, (ridge, _, _, foot) in enumerate(GATE_HILLS)
    )
    craft = "".join(
        f'<path d="{part.d}" fill="none" stroke="{{{{{part.color}}}}}" stroke-width="{part.line}"/>'
        if part.line else f'<path d="{part.d}" fill="{{{{{part.color}}}}}"/>'
        for part in boat()
    )
    body = (
        f'<rect width="{width}" height="{height}" fill="{{{{title-bg}}}}"/>'
        + '<g transform="translate({1} {2}) scale({0})">'.format(*place)
        + circle(OUTER, 'fill="{{gate}}"')
        + circle(OUTER - 9, 'fill="none" stroke="{{title-bg}}" stroke-width="1.4" stroke-opacity=".7"')
        + circle(INNER, 'fill="{{view}}"')
        + '<g clip-path="url(#gate)"><circle cx="1075" cy="272" r="50" fill="{{moon}}"/>' + hills
        + f'<path d="{GATE_WATER}" fill="none" stroke="{{{{mist-3}}}}" stroke-width="1.6" stroke-linecap="round"/>'
        + f'<g transform="translate(1180 628) scale(.8)" stroke-linecap="round">{craft}</g></g>'
        + flat_blossom(TITLE_BRANCHES, TITLE_FLOWERS, TITLE_BUDS) + "</g>"
    )
    return svg(body, width, height, defs)


def title_slide():
    return title_scene(WIDTH, HEIGHT, TITLE_PLACE)


def page_banner():
    return title_scene(*BANNER)


def section_slide():
    ink = "{{section-text}}"
    defs = "".join(fade(f"s{i}", c, t, f) for i, (_, c, t, f) in enumerate(SECTION_HILLS))
    hills = "".join(
        f'<path d="{mountain(ridge, foot)}" fill="url(#s{i})" fill-opacity=".45"/>'
        f'<path d="{smooth(ridge)}" fill="none" stroke="{ink}" stroke-opacity=".3" stroke-width="1.3"/>'
        for i, (ridge, _, _, foot) in enumerate(SECTION_HILLS)
    )
    strands, leaves = willow()
    body = (
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{{{{section-bg}}}}"/>'
        f'<circle cx="880" cy="250" r="86" fill="none" stroke="{ink}" stroke-opacity=".45" stroke-width="1.6"/>'
        + hills
        + f'<g transform="translate(1120 716) scale(1.06)" fill="none" stroke="{ink}" stroke-opacity=".8" '
        f'stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">{flat_parts(pavilion())}</g>'
        f'<path d="{SECTION_WATER}" fill="none" stroke="{ink}" stroke-opacity=".45" stroke-width="1.5" stroke-linecap="round"/>'
        f'<path d="{strands}" fill="none" stroke="{ink}" stroke-opacity=".45" stroke-width="1.1"/>'
        f'<path d="{leaves}" fill="{ink}" fill-opacity=".4"/>'
    )
    return svg(body, defs=defs)


def page_corner():
    return svg(flat_blossom(CORNER_BRANCHES, CORNER_FLOWERS, CORNER_BUDS), 300, 120, fit="xMaxYMin meet")


BORDER_LINES = [(10, 3, 0), (20, 4, 40), (30, 3.4, 85)]


def border_wave(y, height, start):
    """A slow swell that repeats every 160."""
    return smooth([
        (x, y + height * math.sin(math.tau * (x + start) / 160) + 0.4 * height * math.sin(math.tau * (2 * x + start) / 160))
        for x in range(-40, 201, 10)
    ])


def page_border():
    lines = "".join(
        f'<path d="{border_wave(*line)}" stroke-opacity="{0.3 + 0.13 * i:.2f}"/>' for i, line in enumerate(BORDER_LINES)
    )
    return svg(f'<g fill="none" stroke="{{{{accent}}}}" stroke-width="1.2">{lines}</g>', 160, 40, fit="none")


# The same scenes in relief

def relief_hills(relief, hills, base, height, prefix, clip=""):
    rock = 0.5 - abs(noise(relief.surface.shape, 46, 21, stretch=(1.7, 0.7), octaves=5))
    for i, (ridge, color, top, foot) in enumerate(hills):
        def fall(y, top=top, foot=foot):
            return (1 - ((y - top) / (foot - top)).clip(0, 1)) ** 0.8
        relief.add(
            f'<g {clip}><path d="{mountain(ridge, foot)}"/></g>', f"url(#{prefix}{i})",
            z=lambda x, y, i=i: base + (height + 5 * i) * fall(y), edge=5, texture=rock * 20 * fall(relief.y), sink=True,
        )


def relief_scene(width, height, place, scale=1.2):
    clip = 'clip-path="url(#gate)"'
    defs = clip_circle(INNER) + "".join(fade(f"m{i}", c, t, f) for i, (_, c, t, f) in enumerate(GATE_HILLS))
    relief = Relief(width, height, scale, defs=defs, place=place)
    relief.add(circle(OUTER), "{{gate}}", z=22, edge=12)
    for radius in (OUTER - 14, INNER + 14):
        relief.add(circle(radius), "{{branch}}", rise=-3, line=2.4, edge=1.2, opacity=0.35)
    for i in range(36):  # carved cloud-head studs around the frame
        a = math.tau * i / 36
        x, y = GATE[0] + (OUTER + INNER) / 2 * math.cos(a), GATE[1] + (OUTER + INNER) / 2 * math.sin(a)
        relief.add(
            f'<path transform="translate({num(x)} {num(y)}) rotate({num(math.degrees(a) + 90)})" '
            'd="M-15 4C-17 -5 -7 -8 -4 -2C-4 -9 4 -9 4 -2C7 -8 17 -5 15 4"/>',
            "{{branch}}", rise=2.6, line=2.2, edge=1.1, opacity=0.3,
        )
    relief.add(circle(INNER), "{{view}}", z=-6, edge=1)
    relief.add('<circle cx="1075" cy="272" r="50"/>', "{{moon}}", z=-3, edge=5, dome=4)
    relief_hills(relief, GATE_HILLS, -6, 9, "m", clip)
    relief.add(f'<path d="{GATE_WATER}"/>', "{{mist-3}}", rise=2.6, line=3, edge=1.5)
    for part in boat():
        shape = f'<path transform="translate(1180 628) scale(.8)" d="{part.d}"/>'
        color = f"{{{{{part.color}}}}}"
        if part.line:
            relief.add(shape, color, rise=part.z, line=part.line, edge=1)
        else:
            relief.add(shape, color, z=part.z - 5, edge=part.edge)
    relief_blossom(relief, TITLE_BRANCHES, TITLE_FLOWERS, TITLE_BUDS, 20)
    return relief


def relief_title():
    return relief_scene(WIDTH, HEIGHT, TITLE_PLACE)


def relief_banner():
    return relief_scene(*BANNER, scale=0.9)


def relief_section():
    defs = "".join(fade(f"s{i}", c, t, f) for i, (_, c, t, f) in enumerate(SECTION_HILLS))
    relief = Relief(WIDTH, HEIGHT, defs=defs)
    relief.add('<circle cx="880" cy="250" r="86"/>', "{{sec-moon}}", z=6, edge=5, dome=6)
    relief_hills(relief, SECTION_HILLS, 0, 14, "s")
    relief.add_parts(pavilion(), 1120, 716, 1.06, 12)
    relief.add(f'<path d="{SECTION_WATER}"/>', "{{sec-stone}}", rise=3.4, line=3.4, edge=1.7, opacity=0.75)
    strands, leaves = willow()
    relief.add(f'<path d="{strands}"/>', "{{sec-hill-3}}", rise=4, line=2.2, edge=1.1)
    relief.add(f'<path d="{leaves}"/>', "{{sec-stone}}", rise=7, edge=3)
    return relief


def relief_corner():
    relief = Relief(300, 160, scale=2)  # room for the shadow
    relief_blossom(relief, CORNER_BRANCHES, CORNER_FLOWERS, CORNER_BUDS, 5)
    return relief


def relief_border():
    relief = Relief(160, 40, scale=3, wrap=True)
    for i, line in enumerate(BORDER_LINES):
        d = border_wave(*line)
        relief.add(f'<path d="{d}V60H-40Z"/>', ("{{wave-2}}", "{{wave-1}}", "{{wave-2}}")[i], z=2 + 3 * i, edge=5)
    return relief
