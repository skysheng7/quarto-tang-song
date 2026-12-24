"""Draw the artwork for the ornate style.

Run from the repo root: python scripts/draw_motifs.py [tang|song]
Needs: pip install numpy scipy pillow resvg-py

Writes _extensions/tang/motifs/<dynasty>-<2d|3d>/. Names in double braces, such
as {{gold}}, are filled with the palette's colors when the slides are rendered.
The 3D versions are a flat SVG plus a WebP with the light and shadow, and a PNG
of the same light and shadow for PDFs.
"""

import importlib
import sys
from pathlib import Path

from drawing import svg
from relief import print_layer

# Width in pixels of the light and shadow for PDFs
PRINT_WIDTHS = {"banner": 1800, "corner": 420, "border": 240}

MOTIFS = Path(__file__).parent.parent / "_extensions" / "tang" / "motifs"


def save(path, data):
    path.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)
    print(f"{path.relative_to(MOTIFS)}: {path.stat().st_size / 1024:.0f} KB")


def draw(dynasty):
    art = importlib.import_module(f"{dynasty}_art")
    flat, relief = MOTIFS / f"{dynasty}-2d", MOTIFS / f"{dynasty}-3d"
    for folder in (flat, relief):
        folder.mkdir(parents=True, exist_ok=True)

    save(flat / "title.svg", art.title_slide())
    save(flat / "banner.svg", art.page_banner())
    save(flat / "section.svg", art.section_slide())
    save(flat / "corner.svg", art.page_corner())
    save(flat / "border.svg", art.page_border())

    backgrounds = {"title": "{{title-bg}}", "banner": "{{title-bg}}", "section": "{{section-bg}}"}
    fits = {"corner": "xMaxYMin meet", "border": "none"}
    for name in ("title", "banner", "section", "corner", "border"):
        scene = getattr(art, f"relief_{name}")()
        fit = fits.get(name, "xMidYMid slice")
        color = backgrounds.get(name)
        page = f'<rect width="100%" height="100%" fill="{color}"/>' if color else ""
        save(relief / f"{name}.svg", svg(page + scene.drawing(), scene.width, scene.height, scene.defs, fit))
        path = relief / f"{name}.webp"
        # A banner ends in the middle of a page, where paper grain would show an edge.
        grain = 0 if name == "banner" else 0.012
        scene.shading(grain=grain).save(path, quality=90, method=6)
        print(f"{path.relative_to(MOTIFS)}: {path.stat().st_size / 1024:.0f} KB")
        if name in PRINT_WIDTHS:
            layer = scene.shading(grain=0)
            if name == "banner":  # a page only shows the right part, as set in tang.lua
                layer = layer.crop((round(layer.width * 0.35), 0, layer.width, layer.height))
            size = (PRINT_WIDTHS[name], round(PRINT_WIDTHS[name] * layer.height / layer.width))
            path = relief / f"{name}-print.png"
            print_layer(layer.resize(size)).save(path, optimize=True)
            print(f"{path.relative_to(MOTIFS)}: {path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    for name in sys.argv[1:] or ["tang", "song"]:
        draw(name)
