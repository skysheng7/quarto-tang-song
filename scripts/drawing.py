"""Shapes shared by the flat (2D) and relief (3D) artwork.

Buildings and branches are lists of Part, so both versions use one drawing.
"""

import math
import random
from dataclasses import dataclass

WIDTH, HEIGHT = 1600, 900
BANNER_WIDTH, BANNER_HEIGHT = 4000, 800  # title art of web pages, always cut off on the left


def num(value):
    return f"{value:.1f}".rstrip("0").rstrip(".")


def smooth(points):
    """A smooth curve through the points (Catmull-Rom spline as Bezier segments)."""
    padded = [points[0], *points, points[-1]]
    path = [f"M{num(points[0][0])} {num(points[0][1])}"]
    for p0, p1, p2, p3 in zip(padded, padded[1:], padded[2:], padded[3:]):
        values = (
            p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
            p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6,
            p2[0], p2[1],
        )
        path.append("C" + " ".join(num(v) for v in values))
    return "".join(path)


def area_below(ridge):
    return f"{smooth(ridge)}V{HEIGHT + 10}H{num(ridge[0][0])}Z"


def svg(body, width=WIDTH, height=HEIGHT, defs="", fit="xMidYMid slice"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" preserveAspectRatio="{fit}">'
        f"<defs>{defs}</defs>{body}</svg>\n"
    )


@dataclass
class Part:
    d: str
    color: str          # palette color used in relief, such as "wood"
    z: float = 0        # height of the top surface in relief, in pixels
    edge: float = 2     # how far the edge is rounded in relief
    line: float = 0     # line width; 0 means a filled shape
    faint: float = 1    # opacity of the line in the flat drawing


# A Tang timber hall: hipped roof, owl-tail ridge ends, brackets and barred windows

def hall():
    """820 wide, centered on x = 0 and standing on y = 0."""
    parts = []

    def shape(d, color, z, edge=2.0, **options):
        parts.append(Part(d, color, z, edge, **options))

    # Stone platform and steps
    shape("M-350 0V-36H350V0Z", "stone", 16)
    shape("M-362 -36H362V-46H-362Z", "stone", 22)
    shape("".join(f"M{x} -36V0" for x in range(-300, 301, 50)), "stone", -2, line=1.6, faint=0.45)
    shape("M-70 0V-46H70V0Z", "stone", 22)
    shape("M-70 -11H70M-70 -23H70M-70 -35H70M-58 0V-46M58 0V-46", "stone", -4, line=1.6)

    # Columns stand further apart in the middle, as in Tang halls
    columns = [-310, -224, -134, -46, 46, 134, 224, 310]
    top, floor = -176, -46
    shape(f"M-314 {floor}V{top}H314V{floor}Z", "wall", 5)
    for i, (left, right) in enumerate(zip(columns, columns[1:])):
        a, b = left + 10, right - 10
        if i in (0, 6):  # plain plaster wall
            continue
        if i in (1, 5):  # barred window
            shape(f"M{a} -84V-150H{b}V-84Z", "roof", 3)
            shape(
                "".join(f"M{num(a + (b - a) * k / 9)} -84V-150" for k in range(1, 9)),
                "wood", 4, line=3, faint=0.7,
            )
        else:  # double doors with rows of studs
            middle = (a + b) / 2
            shape(f"M{a} {floor}V-156H{b}V{floor}Z", "wood", 7)
            shape(f"M{num(middle)} {floor}V-156", "wood", -4, line=2)
            shape(
                "".join(
                    f"M{num(a + (b - a) * (k + 0.5) / 8)} {y}h.01"
                    for y in (-138, -112, -86, -62) for k in range(8)
                ),
                "trim", 3, line=3.4, faint=0.7,
            )
    for x in columns:
        shape(f"M{x - 5} {floor}V{top}H{x + 5}V{floor}Z", "wood", 15, 5)
    shape(f"M-326 {top}H326V{top - 9}H-326Z", "trim", 17)

    # Brackets: stepped arms on the columns, inverted-V struts between them
    base = top - 9
    shape(f"M-320 {base}V{base - 33}H320V{base}Z", "wall", 6, faint=0)
    for x in columns:
        shape(
            f"M{x - 5} {base}V{base - 8}H{x + 5}V{base}Z"
            f"M{x - 17} {base - 18}Q{x - 15} {base - 9} {x - 5} {base - 8}H{x + 5}"
            f"Q{x + 15} {base - 9} {x + 17} {base - 18}Z",
            "wood", 18,
        )
        shape(
            f"M{x - 28} {base - 31}Q{x - 25} {base - 20} {x - 14} {base - 19}H{x + 14}"
            f"Q{x + 25} {base - 20} {x + 28} {base - 31}Z",
            "trim", 23,
        )
    for left, right in zip(columns, columns[1:]):
        x = (left + right) / 2
        shape(
            f"M{num(x - 17)} {base}Q{num(x - 5)} {base - 6} {num(x)} {base - 22}"
            f"Q{num(x + 5)} {base - 6} {num(x + 17)} {base}",
            "wood", 6, line=3.4,
        )
        shape(f"M{num(x - 7)} {base - 22}H{num(x + 7)}V{base - 30}H{num(x - 7)}Z", "trim", 14)

    # Roof: gently curved slopes, corners lifted at the ends
    eave = base - 32
    ridge_y, ridge, lift = eave - 128, 196, 20
    shape(
        f"M-406 {eave - lift + 1}Q-356 {eave} -280 {eave + 2}H280Q356 {eave} 406 {eave - lift + 1}"
        f"V{eave - lift + 9}Q356 {eave + 8} 280 {eave + 10}H-280Q-356 {eave + 8} -406 {eave - lift + 9}Z",
        "wood", 26,
    )
    shape(
        f"M-{ridge} {ridge_y}H{ridge}"
        f"C{ridge + 48} {ridge_y + 66} {ridge + 122} {eave - 32} 410 {eave - lift}"
        f"Q360 {eave - 1} 280 {eave + 2}H-280Q-360 {eave - 1} -410 {eave - lift}"
        f"C-{ridge + 122} {eave - 32} -{ridge + 48} {ridge_y + 66} -{ridge} {ridge_y}Z",
        "roof", 34, 5,
    )
    tiles = []
    for k in range(-19, 20):
        s = k / 20
        x_top, x_low = s * ridge, s * 404
        y_low = eave + 2 - lift * max(0, (abs(s) - 0.66) / 0.34) ** 2
        tiles.append(
            f"M{num(x_top)} {ridge_y}Q{num(x_top + (x_low - x_top) * 0.36)} "
            f"{num(ridge_y + (y_low - ridge_y) * 0.62)} {num(x_low)} {num(y_low)}"
        )
    shape("".join(tiles), "roof", 7, line=8, faint=0.5)
    shape(f"M-{ridge + 4} {ridge_y + 2}V{ridge_y - 11}H{ridge + 4}V{ridge_y + 2}Z", "trim", 42, 4)
    for side in (-1, 1):  # chiwei, the owl-tail ornaments
        x = side * (ridge + 6)
        shape(
            f"M{x} {ridge_y + 2}C{x + side * 14} {ridge_y - 14} {x + side * 12} {ridge_y - 38} {x - side * 12} {ridge_y - 48}"
            f"C{x - side * 2} {ridge_y - 34} {x - side * 12} {ridge_y - 24} {x - side * 22} {ridge_y - 11}V{ridge_y + 2}Z",
            "trim", 46, 6,
        )
        shape(f"M{x} {ridge_y - 8}Q{x + side * 4} {ridge_y - 26} {x - side * 6} {ridge_y - 38}", "trim", -4, line=1.8)
    return parts


# A Song garden pavilion: light posts, a pointed roof and sharply raised corners

def pavilion():
    """About 460 wide with a railed walkway to the right; the deck is at y = 0."""
    parts = []

    def shape(d, color, z, edge=2.0, **options):
        parts.append(Part(d, color, z, edge, **options))

    # Piles in the water, then the deck
    for x in [*range(-160, 161, 64), *range(230, 700, 78)]:
        shape(f"M{x - 5} 8H{x + 5}V52H{x - 5}Z", "wood", 6, 4)
    shape("M-196 0H196V11H-196Z", "stone", 16)
    shape("M196 2H720V11H196Z", "stone", 11)

    posts = [-140, -52, 52, 140]
    eave = -178
    # Back railing seen between the posts, and the walkway railing
    for a, b in [(-140, -52), (52, 140)]:
        shape(f"M{a} -44H{b}M{a} -14H{b}", "wood", 5, line=3.4)
        shape("".join(f"M{num(a + (b - a) * k / 8)} -44V-14" for k in range(1, 8)), "wood", 4, line=2, faint=0.75)
    shape("M160 -40H720M160 -12H720", "wood", 5, line=3.2)
    shape("".join(f"M{x} -40V-12" for x in range(172, 720, 13)), "wood", 4, line=1.8, faint=0.6)
    for x in range(230, 700, 78):
        shape(f"M{x - 4} 2V-50H{x + 4}V2Z", "wood", 13, 3)
        shape(f"M{x} -54h.01", "trim", 12, line=9)
    # Hanging lattice under the eave
    shape("M-140 -150H140M-140 -170H140", "wood", 6, line=2.6)
    shape(
        "".join(f"M{x} -170V-150M{x} -160H{x + 10}" for x in range(-130, 131, 20)),
        "wood", 5, line=1.8, faint=0.75,
    )
    for x in posts:
        shape(f"M{x - 5} 0V{eave}H{x + 5}V0Z", "wood", 15, 5)
        shape(f"M{x - 9} 0V-9H{x + 9}V0Z", "stone", 19)
    for x, side in zip(posts, (1, 1, -1, -1)):  # curved corner braces
        shape(f"M{x + side * 5} -128Q{x + side * 8} -148 {x + side * 30} -150H{x + side * 5}Z", "wood", 9)
    shape(f"M-156 {eave}H156V{eave - 9}H-156Z", "trim", 18)

    # Roof
    tip_y, peak = eave - 52, eave - 158
    under = eave - 8
    roof_edge = f"Q150 {under + 2} 90 {under}H-90Q-150 {under + 2} -236 {tip_y}"
    shape(
        f"M236 {tip_y}{roof_edge}L-226 {tip_y + 10}Q-148 {under + 12} -90 {under + 9}H90"
        f"Q148 {under + 12} 226 {tip_y + 10}Z",
        "wood", 24,
    )
    shape(
        f"M0 {peak}C16 {peak + 62} 96 {under - 34} 236 {tip_y}{roof_edge}"
        f"C-96 {under - 34} -16 {peak + 62} 0 {peak}Z",
        "roof", 32, 5,
    )
    tiles = []
    for k in range(-11, 12):
        s = k / 12
        x_low = s * 214
        y_low = under - 40 * max(0, (abs(s) - 0.45) / 0.55) ** 2
        # Rows of tiles start lower down where the roof is too narrow for all of them.
        t = 0 if k % 4 == 0 else 0.4 if k % 2 == 0 else 0.62
        x0, y0, x1, y1 = s * 7, peak + 22, x_low * 0.3, peak + (y_low - peak) * 0.72
        start = [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2 for p0, p1, p2 in ((x0, x1, x_low), (y0, y1, y_low))]
        bend = [(1 - t) * p1 + t * p2 for p1, p2 in ((x1, x_low), (y1, y_low))]
        tiles.append(f"M{num(start[0])} {num(start[1])}Q{num(bend[0])} {num(bend[1])} {num(x_low)} {num(y_low)}")
    shape("".join(tiles), "roof", 6, line=6.5, faint=0.5)
    for side in (-1, 1):  # hip ridges running out to the raised corners
        shape(
            f"M{side * 3} {peak + 4}C{side * 20} {peak + 66} {side * 100} {under - 36} {side * 240} {tip_y - 4}",
            "trim", 8, line=5,
        )
    shape(f"M-7 {peak + 10}Q-12 {peak - 4} 0 {peak - 10}Q12 {peak - 4} 7 {peak + 10}Z", "trim", 40, 5)
    shape(f"M-9 {peak - 18}A9 9 0 1 1 9 {peak - 18}A9 9 0 1 1 -9 {peak - 18}Z", "trim", 44, 8)
    shape(f"M-3 {peak - 26}L0 {peak - 48}L3 {peak - 26}Z", "trim", 42, 2)
    return parts


# Plum blossom on an old branch

def tapered(points, start, end, wobble=0.0, seed=1):
    """A branch along the points that narrows from `start` to `end` wide."""
    rng = random.Random(seed)
    dense = []
    padded = [points[0], *points, points[-1]]
    for p0, p1, p2, p3 in zip(padded, padded[1:], padded[2:], padded[3:]):
        for step in range(8):
            t = step / 8
            dense.append(tuple(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                for a, b, c, d in zip(p0, p1, p2, p3)
            ))
    dense.append(points[-1])
    left, right = [], []
    for i, (x, y) in enumerate(dense):
        ahead, behind = dense[min(i + 1, len(dense) - 1)], dense[max(i - 1, 0)]
        dx, dy = ahead[0] - behind[0], ahead[1] - behind[1]
        length = math.hypot(dx, dy) or 1
        width = start + (end - start) * (i / (len(dense) - 1)) ** 0.8
        for side, sign in ((left, 1), (right, -1)):
            half = width / 2 * (1 + rng.uniform(-wobble, wobble))
            side.append((x - sign * dy / length * half, y + sign * dx / length * half))
    outline = smooth(left[::2] + [left[-1]])
    back = smooth(([right[-1]] + right[::-1][::2] + [right[0]]))
    return outline + "L" + back[1:] + "Z"


def blossom_petal(size):
    """One round, slightly notched petal pointing up from the center."""
    s = size
    return (
        f"M0 0C{num(-0.3 * s)} {num(-0.12 * s)} {num(-0.62 * s)} {num(-0.42 * s)} {num(-0.5 * s)} {num(-0.78 * s)}"
        f"C{num(-0.4 * s)} {num(-1.04 * s)} {num(-0.12 * s)} {num(-1.06 * s)} 0 {num(-0.94 * s)}"
        f"C{num(0.12 * s)} {num(-1.06 * s)} {num(0.4 * s)} {num(-1.04 * s)} {num(0.5 * s)} {num(-0.78 * s)}"
        f"C{num(0.62 * s)} {num(-0.42 * s)} {num(0.3 * s)} {num(-0.12 * s)} 0 0Z"
    )


def stamens(size, turn):
    lines, dots = "", ""
    for i in range(9):
        a = math.radians(turn + 40 * i + (8 if i % 2 else -6))
        r = size * (0.52 if i % 2 else 0.4)
        lines += f"M0 0L{num(r * math.cos(a))} {num(r * math.sin(a))}"
        dots += f"M{num(r * math.cos(a))} {num(r * math.sin(a))}h.01"
    return lines, dots


def flat_parts(parts):
    """Parts as line art: solid shapes hide what is behind them."""
    drawing = ""
    for part in parts:
        if not part.faint:
            continue
        faint = f' stroke-opacity="{part.faint}"' if part.faint != 1 else ""
        if "h.01" in part.d:  # dots
            drawing += f'<path d="{part.d}" fill="none" stroke-width="{min(part.line, 4)}"{faint}/>'
        elif part.line:
            drawing += f'<path d="{part.d}" fill="none"{faint}/>'
        else:
            drawing += f'<path d="{part.d}" fill="{{{{section-bg}}}}"{faint}/>'
    return drawing
