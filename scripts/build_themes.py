"""Turn the color palettes into themes the template can use.

Run from the repo root: python scripts/build_themes.py

Reads palettes/palettes.json (collected from images) and palettes/mixes.json
(new combinations), decides which color does which job, and writes
_extensions/tang/palettes.json. Colors are made lighter or darker only as far
as needed to stay readable. Roles in palettes/tuned_roles.json are used as is.
"""

import json
from pathlib import Path

from check_palettes import contrast

ROOT = Path(__file__).parent.parent
OUTPUT = ROOT / "_extensions" / "tang" / "palettes.json"

DARK = """ye-bo-qing-hui mu-lan-jiu-jin mu-guang-zi-jin hai-wu-fen-cheng ji-guang-lv-zi
song-hua-ya-qing teng-huang-mo-lv qiu-xiang-wu-jin zhu-sha-xuan-qing shi-qing-ming-huang
bao-xiang-qiu-lan mo-pao-jin-zhang liu-li-jin-guang chi-jin-yun-hai shi-qing-liu-lan
hu-po-chen-xiang gu-bao-lv-hong ou-he-zi-tan song-yan-hai-tang xi-qu-lian-pu
qian-li-jiang-shan tang-gong-ye-yan""".split()
VIVID = """sheng-tang-qi-se shi-liu-fei-xia kong-que-cui-ying bao-xiang-qing-shan juan-se-zi-tan
yan-zhi-yue-bai tian-shui-bi-zhu-sha-hong dun-huang-bi-hua mo-hong-jin-sha mu-dan-yan-zhi
sheng-tang-qi-xiang liu-jin-qing-lan guo-se-emperor guo-se-interior
guo-se-county-princess tao-hong-kong-que gu-lan-mi-jin zhu-sha-shen-he gong-qiang-ying-xue
gu-gong-dan-chi you-lan-tang-cheng yan-zhi-kong-que""".split()

# Traditional pigments for meanings a palette may have no color for.
PINE_GREEN, OCHRE, CINNABAR = "#3E6340", "#946316", "#A0452E"
GOLD = "#C2A06A"


# OKLab keeps the hue steady when a color is made lighter or darker.
def to_oklab(color):
    rgb = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def to_hex(lab):
    lightness, a, b = lab
    l = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )
    rgb = [min(max(c, 0), 1) for c in rgb]
    rgb = [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in rgb]
    return "#" + "".join(f"{round(c * 255):02X}" for c in rgb)


def lightness(color):
    return to_oklab(color)[0]


def chroma(color):
    _, a, b = to_oklab(color)
    return (a * a + b * b) ** 0.5


def distance(first, second):
    return sum((x - y) ** 2 for x, y in zip(to_oklab(first), to_oklab(second))) ** 0.5


def mix(first, second, share):
    """Blend in `share` of the second color."""
    pairs = zip(to_oklab(first), to_oklab(second))
    return to_hex([x * (1 - share) + y * share for x, y in pairs])


def with_lightness(color, target, max_chroma=1.0):
    _, a, b = to_oklab(color)
    scale = min(1, max_chroma / max(chroma(color), 1e-6))
    return to_hex((target, a * scale, b * scale))


def readable(color, backgrounds, minimum):
    """Move a color away from the backgrounds until it is readable on all of them."""
    step = 0.01 if lightness(backgrounds[0]) < 0.6 else -0.01
    level = lightness(color)
    while min(contrast(color, back) for back in backgrounds) < minimum:
        level += step
        if not 0 < level < 1:
            raise ValueError(f"no readable version of {color} on {backgrounds}")
        color = with_lightness(color, level)
    return color


def most_colorful(colors, avoid=(), default=None):
    """The strongest color that is clearly different from the ones to avoid."""
    options = [c for c in colors if chroma(c) > 0.03 and all(distance(c, a) > 0.09 for a in avoid)]
    return max(options, key=chroma, default=default)


def assign_roles(colors, scheme):
    ordered = sorted(colors, key=lightness)
    darkest, lightest = ordered[0], ordered[-1]
    # A strong "lightest" color would make a loud page, so tone it down.
    tint = 0.035 if lightness(lightest) > 0.85 else 0.016
    paper = with_lightness(lightest, max(lightness(lightest), 0.93), max_chroma=tint)

    if scheme == "dark":
        bg = with_lightness(darkest, min(lightness(darkest), 0.33), max_chroma=0.09)
        text = paper
        panel = mix(bg, text, 0.09)
        heading_pool = [c for c in colors if lightness(c) > 0.6] or [lightest]
        others = [c for c in colors if lightness(c) > 0.45]
        section = next((c for c in ordered[1:] if lightness(c) < 0.62), panel)
    else:
        bg = paper
        text = with_lightness(darkest, min(lightness(darkest), 0.4), max_chroma=0.06)
        text = readable(text, [bg], 7)
        panel = mix(bg, most_colorful(colors, avoid=[bg], default=text), 0.12)
        heading_pool = [c for c in colors if lightness(c) < 0.66] or [darkest]
        others = [c for c in colors if lightness(c) < 0.8]
        section = None

    pages = [bg, panel]
    main = most_colorful(heading_pool, default=heading_pool[0])
    heading = readable(main, pages, 4.5)
    accent = most_colorful(others, avoid=[bg, main], default=main)
    link = readable(accent, pages, 4.5)
    section_bg = readable(section, [paper], 4.6) if section else heading
    title_bg = heading if scheme == "vivid" else bg
    title_text = paper if scheme == "vivid" else text

    return {
        "bg": bg,
        "panel": panel,
        "text": text,
        "muted": readable(mix(text, bg, 0.3), pages, 4.5),
        "heading": heading,
        "link": link,
        "accent": readable(accent, [bg], 1.8),
        "line": mix(bg, accent, 0.4),
        "title-bg": title_bg,
        "title-text": title_text,
        "section-bg": section_bg,
        "section-text": paper,
        "code-keyword": heading,
        "code-function": link,
        "code-string": readable(PINE_GREEN, pages, 4.5),
        "code-number": readable(OCHRE, pages, 4.5),
        "code-comment": readable(mix(text, bg, 0.35), pages, 4.5),
        "note": readable(accent, [panel], 3),
        "tip": readable(PINE_GREEN, [panel], 3),
        "important": readable(main, [panel], 3),
        "warning": readable(OCHRE, [panel], 3),
        "caution": readable(CINNABAR, [panel], 3),
    }


def assign_art(colors, roles, scheme):
    """Colors for the ornate artwork, chosen to stand out from the background they sit on."""
    vivid = scheme == "vivid"
    bg, paper = roles["title-bg"], roles["section-text"]
    visible = [c for c in colors if distance(c, bg) > 0.12]
    first = most_colorful(visible, default=mix(bg, roles["title-text"], 0.5))
    second = most_colorful(visible, avoid=[first], default=mix(first, roles["title-text"], 0.35))
    # Gold lines: the palette's own gold if it has one.
    golden = [c for c in colors if distance(c, GOLD) < 0.13 and distance(c, bg) > 0.2]
    gold = min(golden, key=lambda c: distance(c, GOLD), default=GOLD)
    return {
        "hill-1": mix(bg, second, 0.3),
        "hill-2": mix(bg, first, 0.45),
        "hill-3": mix(bg, second, 0.65),
        "hill-4": mix(bg, first, 0.85),
        "petal-1": mix(paper, second, 0.12),
        "petal-2": first,
        "petal-3": second,
        "petal-4": mix(first, paper, 0.55),
        "gold": readable(gold, [bg], 1.9),
        # A red seal disappears on a colored title slide, so it is reversed there.
        "seal-bg": roles["title-text"] if vivid else roles["caution"],
        "seal-text": bg,
        **window_colors(roles, scheme, first, second),
        **section_colors(colors, roles, gold),
        "wave-1": mix(roles["bg"], roles["accent"], 0.3),
        "wave-2": mix(roles["bg"], roles["accent"], 0.12),
    }


def window_colors(roles, scheme, first, second):
    """The Song title slide: a moon gate, misty hills and a branch of blossom."""
    bg, paper, text = roles["title-bg"], roles["section-text"], roles["title-text"]
    if scheme == "dark":
        view = mix(bg, paper, 0.16)
        branch, blossom = mix(bg, paper, 0.5), mix(paper, first, 0.2)
        gate = mix(bg, paper, 0.32)
    else:
        view = mix(paper, second, 0.14)
        branch, blossom = mix(roles["text"], roles["heading"], 0.2), mix(first, "#FFFFFF", 0.62)
        gate = mix(bg, text, 0.3 if scheme == "vivid" else 0.22)
    far = paper if scheme == "dark" else roles["text"]
    return {
        "view": view,
        "moon": mix(view, paper, 0.75) if scheme == "dark" else mix(view, "#FFFFFF", 0.75),
        "gate": gate,
        "mist-1": mix(view, mix(second, far, 0.2), 0.22),
        "mist-2": mix(view, mix(first, far, 0.2), 0.4),
        "mist-3": mix(view, mix(second, far, 0.3), 0.62),
        "branch": branch,
        "blossom": blossom,
        "blossom-deep": mix(blossom, first, 0.6),
    }


def section_colors(colors, roles, gold):
    """Painted buildings in front of the section background."""
    bg, paper = roles["section-bg"], roles["section-text"]
    visible = [c for c in colors if distance(c, bg) > 0.16]
    roof = most_colorful(visible, default=mix(bg, "#000000", 0.35))
    wood = most_colorful(visible, avoid=[roof], default=mix(bg, "#000000", 0.45))
    trim = readable(gold, [bg], 1.9) if distance(gold, bg) > 0.1 else mix(bg, paper, 0.7)
    if lightness(wood) > 0.72:  # posts should read as solid against the plaster
        wood = mix(wood, roles["text"] if lightness(roles["text"]) < 0.5 else bg, 0.45)
    return {
        "sec-roof": roof,
        "sec-wood": wood,
        "sec-wall": mix(paper, bg, 0.08),
        "sec-stone": mix(paper, bg, 0.3),
        "sec-trim": trim,
        "sec-moon": mix(bg, paper, 0.8),
        "sec-hill-1": mix(bg, paper, 0.12),
        "sec-hill-2": mix(bg, paper, 0.24),
        "sec-hill-3": mix(bg, paper, 0.4),
        "sec-water": mix(bg, paper, 0.1),
    }


def scheme_of(palette):
    if palette["id"] in DARK:
        return "dark"
    if palette["id"] in VIVID:
        return "vivid"
    return palette.get("scheme", "light")


def load(name):
    return json.loads((ROOT / "palettes" / name).read_text(encoding="utf-8"))


def main():
    tuned = load("tuned_roles.json")
    themes = {}
    for name, origin in [("palettes.json", "collected"), ("mixes.json", "mixed")]:
        for palette in load(name)["palettes"]:
            colors = [color["hex"] for color in palette["colors"]]
            choice = tuned.get(palette["id"]) or {"scheme": scheme_of(palette)}
            roles = choice.get("roles") or assign_roles(colors, choice["scheme"])
            themes[palette["id"]] = {
                "name_zh": palette["name_zh"],
                "name_en": palette["name_en"],
                "origin": origin,
                "dynasty": palette["dynasty"],
                "scheme": choice["scheme"],
                "colors": colors,
                "roles": roles,
                "art": assign_art(colors, roles, choice["scheme"]),
            }
    lines = [f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in themes.items()]
    OUTPUT.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")
    print(f"Wrote {len(themes)} themes to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
