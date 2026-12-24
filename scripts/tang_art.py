"""Tang artwork: a baoxiang flower, layered hills, rolled clouds, a timber hall."""

import math

from drawing import BANNER_HEIGHT, BANNER_WIDTH, HEIGHT, WIDTH, area_below, flat_parts, hall, num, smooth, svg
from relief import Relief, noise

# Baoxiang flower: rings of cusped petals, a Tang textile and mural pattern

def petal(inner, outer, half_width):
    """One three-lobed petal pointing up from the center."""
    h, w = outer - inner, half_width
    right = [
        (0.45, 0, 1.15, 0.22, 1.2, 0.52, 0.74, 0.66),
        (0.74, 0.66, 0.8, 0.88, 0.3, 0.92, 0, 1),
    ]
    path = f"M{num(-0.45 * w)} {num(-inner)}"
    for x0, y0, x1, y1, x2, y2, x3, y3 in right:
        path += "C" + " ".join(
            num(v) for x, y in [(x1, y1), (x2, y2), (x3, y3)] for v in (-x * w, -(inner + y * h))
        )
    for x0, y0, x1, y1, x2, y2, x3, y3 in reversed(right):
        path += "C" + " ".join(
            num(v) for x, y in [(x2, y2), (x1, y1), (x0, y0)] for v in (x * w, -(inner + y * h))
        )
    return path + "Z"


def ring(count, inner, outer, fill, echo, turn=0.0):
    half_width = math.pi * (inner + 0.55 * (outer - inner)) / count * 1.04
    h = outer - inner
    shape = (
        f'<path d="{petal(inner, outer, half_width)}" fill="{fill}"/>'
        f'<path d="{petal(inner + 0.08 * h, outer - 0.17 * h, half_width * 0.74)}" fill="{echo}"/>'
        f'<path d="{petal(inner + 0.16 * h, outer - 0.4 * h, half_width * 0.4)}" fill="{fill}"/>'
    )
    return "".join(
        f'<g transform="rotate({num(360 / count * (i + turn))})">{shape}</g>' for i in range(count)
    )


def flower():
    """A baoxiang medallion of radius 230 around the origin."""
    beads = "".join(
        f'<circle cx="{num(26 * math.cos(a))}" cy="{num(26 * math.sin(a))}" r="4.5"/>'
        for a in (math.tau * i / 8 for i in range(8))
    )
    return (
        '<g stroke="{{gold}}" stroke-width="1.6" stroke-linejoin="round">'
        '<circle r="168" fill="{{petal-2}}"/>'
        + ring(12, 128, 230, "{{petal-1}}", "{{petal-2}}")
        + ring(12, 92, 178, "{{petal-3}}", "{{petal-1}}", 0.5)
        + ring(8, 58, 132, "{{petal-2}}", "{{petal-4}}")
        + ring(8, 30, 92, "{{petal-1}}", "{{petal-3}}", 0.5)
        + '<circle r="40" fill="{{petal-4}}"/>'
        + '<g fill="{{gold}}" stroke="none">' + beads + '<circle r="11"/></g></g>'
    )


BANNER_SHIFT = BANNER_WIDTH - WIDTH  # moves the title drawing to the right end of the banner


# Layered hills with thin gold contour lines, after blue-green landscape painting

def hill(ridge, color, index, contours=5, spacing=15):
    gradient = (
        f'<linearGradient id="h{index}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{color}"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity=".45"/></linearGradient>'
    )
    line = smooth(ridge)
    area = (
        f'<path d="{line}V{HEIGHT}H{num(ridge[0][0])}Z" fill="{{{{title-bg}}}}"/>'
        f'<path d="{line}V{HEIGHT}H{num(ridge[0][0])}Z" fill="url(#h{index})"/>'
        f'<path d="{line}" fill="none" stroke="{{{{gold}}}}" stroke-width="2"/>'
    )
    for step in range(1, contours + 1):
        # Lower contours are flatter, so the folds of the hill spread out.
        lowered = [(x, y + step * spacing * (1 + (HEIGHT - y) / 420)) for x, y in ridge]
        area += (
            f'<path d="{smooth(lowered)}" fill="none" stroke="{{{{gold}}}}" '
            f'stroke-width="1" stroke-opacity="{num(0.62 - step * 0.1)}"/>'
        )
    return gradient, area


def ridges():
    return [
        ([(560, 905), (700, 850), (820, 770), (905, 720), (985, 655), (1050, 610), (1120, 640),
          (1200, 590), (1290, 500), (1350, 478), (1420, 530), (1500, 505), (1610, 420)], "{{hill-1}}"),
        ([(330, 905), (520, 862), (690, 800), (800, 770), (910, 700), (975, 682), (1060, 735),
          (1180, 690), (1270, 625), (1330, 612), (1430, 665), (1530, 610), (1610, 580)], "{{hill-2}}"),
        ([(-10, 858), (150, 838), (300, 850), (480, 832), (640, 858), (800, 822), (960, 770),
          (1060, 765), (1180, 800), (1310, 742), (1420, 716), (1520, 738), (1610, 690)], "{{hill-3}}"),
        ([(-10, 812), (90, 806), (210, 846), (360, 878), (560, 884), (760, 872), (960, 845),
          (1140, 850), (1300, 822), (1450, 792), (1610, 800)], "{{hill-4}}"),
    ]


def banner_ridges():
    """The same hills for a wide page banner: lower, with foothills running out to the left."""
    foothills = {
        2: [(-20, 878), (380, 846), (760, 870), (1180, 842), (1600, 866), (2020, 846), (2260, 862)],
        3: [(-20, 846), (300, 872), (700, 852), (1100, 884), (1500, 862), (1900, 880), (2200, 838)],
    }
    return [
        ([(x, lowered(y)) for x, y in foothills.get(i, []) + [(x + BANNER_SHIFT, y) for x, y in ridge]], color)
        for i, (ridge, color) in enumerate(ridges())
    ]


def lowered(y):
    return BANNER_HEIGHT - (HEIGHT - y) * 0.85


def hills(shapes=None):
    drawn = [hill(ridge, color, i) for i, (ridge, color) in enumerate(shapes or ridges())]
    return "".join(d[0] for d in drawn), "".join(d[1] for d in drawn)


# Auspicious clouds: rolled lobes on a flat base with trailing lines

def spiral(cx, cy, radius, direction):
    roll = []
    for i in range(23):
        t = i / 22
        angle = math.pi / 2 + direction * math.tau * (0.25 + 1.5 * t)
        r = radius * (1 - t) ** 0.8 * 0.98 + radius * 0.08
        roll.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    return roll


def lobe(cx, cy, radius, direction, fill):
    """A round lobe whose outline keeps rolling inwards like a ruyi head."""
    roll = spiral(cx, cy, radius, direction)
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{fill}"/>'
        f'<path d="{smooth(roll)}" fill="none"/>'
    )


CLOUD_LOBES = [(-78, -10, 22, 1), (76, -12, 24, -1), (-42, -26, 32, 1), (40, -30, 34, -1), (0, -50, 38, 1)]
CLOUD_CLIP = '<clipPath id="flat"><path d="M-150 -120H150V0H-150Z"/></clipPath>'


def cloud(fill):
    """A cloud about 300 wide whose base line runs along y = 0."""
    tails = "M-200 0H150M-120 12H214M-62 24H96"
    return (
        '<g clip-path="url(#flat)">' + "".join(lobe(*shape, fill) for shape in CLOUD_LOBES) + "</g>"
        f'<path d="{tails}" fill="none"/>'
    )


def cloud_at(x, y, scale, color, opacity, fill, flip=False, width=2.4):
    sx = -scale if flip else scale
    return (
        f'<g transform="translate({x} {y}) scale({num(sx)} {num(scale)})" stroke="{color}" '
        f'stroke-opacity="{opacity}" stroke-width="{width}" stroke-linecap="round">{cloud(fill)}</g>'
    )


# Sea waves: overlapping rows of nested arcs

def waves(width, rows, radius):
    parts = []
    for row in range(rows):
        y = (row + 1) * radius * 0.5 + radius * 0.5
        for i in range(-1, int(width / (2 * radius)) + 2):
            x = 2 * radius * i + (radius if row % 2 else 0)
            for scale in (1, 0.7, 0.4):
                r = radius * scale
                fill = "{{bg}}" if scale == 1 else "none"
                parts.append(f'<path d="M{num(x - r)} {num(y)}A{num(r)} {num(r)} 0 0 1 {num(x + r)} {num(y)}" fill="{fill}"/>')
    return "".join(parts)


def title_scene(width, height, shapes, flower_at, clouds):
    defs, landscape = hills(shapes)
    x, y = flower_at
    body = (
        f'<rect width="{width}" height="{height}" fill="{{{{title-bg}}}}"/>'
        f'<circle cx="{x}" cy="{y}" r="262" fill="none" stroke="{{{{gold}}}}" stroke-opacity=".5"/>'
        f'<circle cx="{x}" cy="{y}" r="272" fill="none" stroke="{{{{gold}}}}" stroke-opacity=".3"/>'
        f'<g transform="translate({x} {y})">{flower()}</g>'
        + landscape
        + cloud_at(*clouds[0], 0.9, "{{gold}}", 1, "{{title-bg}}")
        + cloud_at(*clouds[1], 0.9, "{{gold}}", 1, "{{title-bg}}", flip=True)
    )
    return svg(body, width, height, defs + CLOUD_CLIP)


TITLE = (WIDTH, HEIGHT, None, (1230, 352), [(890, 655), (1440, 330)])


def banner():
    return BANNER_WIDTH, BANNER_HEIGHT, banner_ridges(), (3630, 322), [(3300, 585), (3840, 300)]


def title_slide():
    return title_scene(*TITLE)


def page_banner():
    return title_scene(*banner())


SECTION_GROUND = [(560, 812), (760, 796), (960, 806), (1180, 798), (1400, 808), (1610, 794)]
SECTION_FAR = [(640, 740), (740, 690), (830, 640), (900, 655), (985, 590), (1060, 560), (1150, 600),
               (1260, 520), (1340, 500), (1420, 560), (1500, 545), (1610, 470)]
SECTION_NEAR = [(560, 800), (700, 752), (800, 735), (900, 700), (1000, 720), (1100, 660),
                (1420, 640), (1500, 676), (1610, 610)]


def section_slide():
    ink = "{{section-text}}"
    ground, far, near = smooth(SECTION_GROUND), smooth(SECTION_FAR), smooth(SECTION_NEAR)
    body = (
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{{{{section-bg}}}}"/>'
        f'<g fill="none" stroke="{ink}">'
        f'<circle cx="1310" cy="300" r="150" stroke-opacity=".4" stroke-width="1.6"/>'
        f'<circle cx="1310" cy="300" r="158" stroke-opacity=".2"/>'
        f'<path d="{far}" stroke-opacity=".28" stroke-width="1.4"/>'
        f'<path d="{near}" stroke-opacity=".28" stroke-width="1.4"/></g>'
        + cloud_at(1450, 372, 0.8, ink, 0.45, "{{section-bg}}", flip=True, width=2)
        + cloud_at(820, 560, 0.75, ink, 0.4, "{{section-bg}}", width=2)
        + f'<g transform="translate(1150 800) scale(.94)" fill="none" stroke="{ink}" stroke-opacity=".78" '
        f'stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">{flat_parts(hall())}</g>'
        f'<path d="{ground}" fill="none" stroke="{ink}" stroke-opacity=".5" stroke-width="1.6"/>'
        + cloud_at(620, 850, 0.8, ink, 0.5, "{{section-bg}}", width=2)
        + cloud_at(1270, 866, 0.8, ink, 0.5, "{{section-bg}}", flip=True, width=2)
    )
    return svg(body, defs=CLOUD_CLIP)


def page_corner():
    """A quarter flower for the top right corner of content slides."""
    return svg(f'<g transform="translate(150 0) scale(.62)">{flower()}</g>', 150, 150, fit="xMaxYMin meet")


def page_border():
    """One repeat of the wave band along the bottom edge."""
    body = f'<g stroke="{{{{accent}}}}" stroke-opacity=".6" stroke-width="1.2">{waves(80, 3, 20)}</g>'
    return svg(body, 80, 40, fit="none")


# The same scenes in relief

def relief_ring(relief, center, count, inner, outer, colors, z, turn=0.0):
    """A ring of petals with raised gold rims, their tips curling towards the viewer."""
    cx, cy = center
    half_width = math.pi * (inner + 0.55 * (outer - inner)) / count * 1.04
    h = outer - inner

    def curl(lift):
        def level(x, y):
            along = (((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 - inner) / h
            return z + lift + 9 * along.clip(0, 1) ** 2
        return level

    outline = petal(inner, outer, half_width)
    layers = [
        (outline, "{{gold}}", 6, 3, 0),
        (petal(inner + 0.03 * h, outer - 0.075 * h, half_width * 0.87), colors[0], 2, 4, 0),
        (petal(inner + 0.08 * h, outer - 0.24 * h, half_width * 0.68), "{{gold}}", 7, 2, 0),
        (petal(inner + 0.1 * h, outer - 0.285 * h, half_width * 0.6), colors[1], 5, 5, 0),
        (petal(inner + 0.16 * h, outer - 0.5 * h, half_width * 0.32), colors[0], 7, 5, 5),
    ]
    # Every second petal lies on top of its neighbors, so both edges show.
    for i in [*range(0, count, 2), *range(1, count, 2)]:
        place = f'transform="translate({cx} {cy}) rotate({num(360 / count * (i + turn))})"'
        lap = 4 * (i % 2)
        for d, color, lift, edge, dome in layers:
            relief.add(f'<path {place} d="{d}"/>', color, z=curl(lift + lap), edge=edge, dome=dome)


def relief_flower(relief, center):
    cx, cy = center

    def disc(radius, color, **options):
        relief.add(f'<circle cx="{cx}" cy="{cy}" r="{radius}"/>', color, **options)

    disc(168, "{{petal-2}}", z=8)
    relief_ring(relief, center, 12, 128, 230, ["{{petal-1}}", "{{petal-2}}"], 12)
    relief_ring(relief, center, 12, 92, 178, ["{{petal-3}}", "{{petal-1}}"], 25, 0.5)
    relief_ring(relief, center, 8, 58, 132, ["{{petal-2}}", "{{petal-4}}"], 38)
    relief_ring(relief, center, 8, 30, 92, ["{{petal-1}}", "{{petal-3}}"], 51, 0.5)
    disc(42, "{{gold}}", z=66, edge=5)
    disc(36, "{{petal-4}}", z=62, edge=6)
    for i in range(8):
        a = math.tau * i / 8
        relief.add(
            f'<circle cx="{num(cx + 25 * math.cos(a))}" cy="{num(cy + 25 * math.sin(a))}" r="5"/>',
            "{{gold}}", z=69, edge=5,
        )
    disc(12, "{{gold}}", z=74, edge=12)


def relief_cloud(relief, x, y, scale, color, rim, z, flip=False):
    """Rolled lobes like carved jade, each with a raised spiral."""
    place = f'transform="translate({x} {y}) scale({num(-scale if flip else scale)} {scale})"'
    relief.add(f'<path {place} d="M-190 0H150M-120 12H210M-62 24H96"/>', rim, rise=5, line=3.4 * scale, edge=1.6)
    for i, (cx, cy, radius, direction) in enumerate(CLOUD_LOBES):
        half = math.sqrt(max(radius ** 2 - cy ** 2, 0))
        if cy + radius > 0:  # cut the lobe off at the base line
            outline = f"M{num(cx - half)} 0A{radius} {radius} 0 1 1 {num(cx + half)} 0Z"
        else:
            outline = f"M{cx - radius} {cy}a{radius} {radius} 0 1 1 {2 * radius} 0a{radius} {radius} 0 1 1 {-2 * radius} 0Z"
        lift = z + 3 + 3 * i
        relief.add(f'<path {place} d="{outline}"/>', rim, z=lift + 2, edge=3)
        inset = place[:-1] + f' translate({num(cx * 0.12)} {num(cy * 0.12)}) scale(.88)"'
        relief.add(f'<path {inset} d="{outline}"/>', color, z=lift + 1, edge=6, dome=5)
        inner = [p for p in spiral(cx, cy, radius * 0.86, direction) if p[1] < -2]
        relief.add(f'<path {place} d="{smooth(inner)}"/>', rim, rise=3.5, line=3 * scale, edge=2)


def relief_hills(relief, shapes=None):
    texture = noise(relief.surface.shape, 60, 3, stretch=(1.6, 0.8), octaves=5)
    folds = (0.5 - abs(texture)) * 9
    for i, (ridge, color) in enumerate(shapes or ridges()):
        z = 10 + 16 * i
        relief.add(f'<path d="{area_below(ridge)}"/>', color, z=z, edge=9, texture=folds)
        relief.add(f'<path d="{smooth(ridge)}"/>', "{{gold}}", rise=3, line=4, edge=2)
        for step in range(1, 6):
            lowered = [(x, y + step * 17 * (1 + (HEIGHT - y) / 420)) for x, y in ridge]
            relief.add(
                f'<path d="{smooth(lowered)}"/>', "{{gold}}", rise=-2.4, line=2.6, edge=1.2,
                opacity=num(0.6 - step * 0.08),
            )


def relief_scene(width, height, shapes, flower_at, clouds, scale=1.2):
    relief = Relief(width, height, scale)
    x, y = flower_at
    relief.add(f'<circle cx="{x}" cy="{y}" r="266"/>', "{{gold}}", rise=5, line=5, edge=2.5)
    relief_flower(relief, flower_at)
    relief_hills(relief, shapes)
    relief_cloud(relief, *clouds[0], 0.9, "{{petal-4}}", "{{gold}}", 40)
    relief_cloud(relief, *clouds[1], 0.9, "{{petal-4}}", "{{gold}}", 84, flip=True)
    return relief


def relief_title():
    return relief_scene(*TITLE)


def relief_banner():
    return relief_scene(*banner(), scale=0.9)


def relief_section():
    relief = Relief(WIDTH, HEIGHT)
    relief.add('<circle cx="1310" cy="300" r="160"/>', "{{sec-trim}}", z=6, edge=4)
    relief.add('<circle cx="1310" cy="300" r="152"/>', "{{sec-moon}}", z=5, edge=3, dome=6)
    texture = (0.5 - abs(noise(relief.surface.shape, 60, 5, stretch=(1.6, 0.8), octaves=5))) * 9
    slopes = [
        ([(430, 905), (540, 800), *SECTION_FAR], "{{sec-hill-1}}", 9),
        ([(330, 905), (440, 850), *SECTION_NEAR], "{{sec-hill-2}}", 17),
    ]
    for ridge, color, z in slopes:
        relief.add(f'<path d="{area_below(ridge)}"/>', color, z=z, edge=8, texture=texture)
    relief_cloud(relief, 1450, 372, 0.8, "{{sec-stone}}", "{{sec-trim}}", 26, flip=True)
    relief_cloud(relief, 820, 560, 0.75, "{{sec-stone}}", "{{sec-trim}}", 10)
    relief.add(f'<path d="{area_below([(300, 905), (420, 850), *SECTION_GROUND])}"/>', "{{sec-hill-3}}", z=26, edge=7, texture=texture * 0.5)
    relief.add_parts(hall(), 1150, 806, 0.94, 24)
    relief_cloud(relief, 620, 862, 0.8, "{{sec-stone}}", "{{sec-trim}}", 40)
    relief_cloud(relief, 1270, 872, 0.8, "{{sec-stone}}", "{{sec-trim}}", 62, flip=True)
    return relief


def relief_corner():
    # The canvas is wider than the flower so that its shadow has room.
    relief = Relief(280, 280, scale=1.5)
    relief_flower(relief, (280, 0))
    return relief


def relief_border():
    """One repeat of the waves, carved as overlapping scales."""
    relief = Relief(80, 40, scale=4, wrap=True)
    radius = 20
    for row in range(3):
        y = (row + 1) * radius * 0.5 + radius * 0.5
        for i in range(-1, 4):
            x = 2 * radius * i + (radius if row % 2 else 0)
            for k, scale in enumerate((1, 0.7, 0.4)):
                r = radius * scale
                dome = f'<path d="M{num(x - r)} {num(y)}A{num(r)} {num(r)} 0 0 1 {num(x + r)} {num(y)}Z"/>'
                color = ("{{wave-1}}", "{{wave-2}}", "{{wave-1}}")[k]
                relief.add(dome, color, z=3 + 3 * row + 1.1 * k, edge=2)
    return relief
