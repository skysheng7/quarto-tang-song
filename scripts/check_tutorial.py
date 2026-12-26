"""Offline integrity test for the static Pages bundle. Python standard library only."""
import base64
import gzip
import json
from pathlib import Path
import re
import zlib
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
EXT = ROOT / "_extensions/tang"
ASSETS = DOCS / "assets"
catalog = json.loads((ASSETS / "catalog.json").read_text())
for key in ("fonts", "palettes"):
    assert catalog[key] == json.loads((EXT / f"{key}.json").read_text()), key
for name, sample in catalog["samples"].items():
    assert sample == (ROOT / "scripts/tutorial" / name).read_text(), name
assert (EXT / "typst-template.typ").read_bytes() == (ASSETS / "article.typ").read_bytes()
def menu(name):
    nav = re.search(r"<nav.*?</nav>", (DOCS / name).read_text(), re.S)[0]
    return [link.replace("index.html#", "#") for link in re.findall(r'<a href="([^"]+)"', nav)]
for name in ["palettes.html", "fonts.html"]:
    assert menu(name) == menu("index.html"), f"The menu in {name} differs from index.html"
assert (DOCS / "deck/index.html").is_file(), "No sample deck. Run build_tutorial.py --frames"
for name in ["styles.css", "images/banner.jpg", "images/logo.png"]:
    assert (ROOT / "examples/custom-images" / name).read_bytes() == (ASSETS / "own" / Path(name).name).read_bytes(), name
for asset in ["index.html", "studio.js", "studio.css", "compile.js", "fonts.html", "palettes.html",
              "assets/slides.html", "assets/site.html", "assets/vendor/typst_ts_web_compiler.mjs",
              "assets/vendor/pdf.min.mjs", "assets/vendor/pdf.worker.min.mjs", "assets/vendor/credits.txt"]:
    assert (DOCS / asset).stat().st_size > 0, asset
with gzip.open(ASSETS / "vendor/compiler.gz") as wasm:
    assert wasm.read(4) == b"\0asm"
assert (ASSETS / "fonts/clerical-web.woff2").read_bytes()[:4] == b"wOF2"
for language in ["english", "chinese"]:
    for key, font in catalog["fonts"][language].items():
        file = ASSETS / "fonts" / (font.get("like", key) + ".ttf")
        assert file.stat().st_size > 500, file
assert not any(p.is_symlink() for p in DOCS.rglob("*"))

# A browser reassembles these SVGs from a color table and a shared stream of
# PNG pixels. Verify that every table matches the correct image and checksum.
assert {p.stem for p in (ASSETS / "art").glob("*.json")} == set(catalog["palettes"]), "Stale or missing palette files"
tails = {}
count = 0
for name in catalog["palettes"]:
    choices = json.loads((ASSETS / "art" / f"{name}.json").read_text())
    assert set(choices) == {"tang2d", "tang3d", "song2d", "song3d"}, name
    for style, scenes in choices.items():
        assert set(scenes) == {"corner", "border", "title", "section"}
        for part, svg in scenes.items():
            ET.fromstring(svg)
            entries = re.findall(r'base64,([A-Za-z0-9+/]+){{([a-z0-9-]+)}}', svg)
            assert len(entries) == svg.count("{{"), name
            assert bool(entries) == (part != "border")
            for prefix, key in entries:
                header = base64.b64decode(prefix, validate=True)
                pos = header.index(b"PLTE")
                end = pos + 4 + int.from_bytes(header[pos-4:pos], "big")
                assert zlib.crc32(header[pos:end]) == int.from_bytes(header[end:end+4],"big")
                if key not in tails:
                    pixels = (ASSETS / "art" / (key+".bin")).read_bytes()
                    original = (EXT / "motifs/paintings" / (key+".png")).read_bytes()
                    assert original.endswith(pixels), key
                    tails[key] = len(original) - len(pixels)
                assert len(header) == tails[key] and key.endswith(style[-2:]), key
        count += 1
print(f"Verified {count} palette/dynasty/depth combinations and all preview fonts.")
