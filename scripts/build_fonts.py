"""Prepare the font files in _extensions/tang/fonts/ and fonts/.

Run from the repo root: python scripts/build_fonts.py <folder with the original fonts>
Needs: pip install fonttools brotli jieba

Only people who add or change a font need this. The originals and where to get them
are listed in fonts/README.md. Two kinds of files come out:

- _extensions/tang/fonts/<id>/: Chinese fonts cut into small pieces for web pages,
  for fonts that no public font service offers. A browser loads only the pieces it needs.
- _extensions/tang/fonts/*.ttf (English) and fonts/*.zip (Chinese): fonts for PDFs.

Changed fonts get a new name, as their license asks.
"""

import sys
import zipfile
from collections import Counter
from pathlib import Path

from fontTools import subset
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).parent.parent
WEB = ROOT / "_extensions" / "tang" / "fonts"
PRINT = ROOT / "fonts"
PIECE = 120  # characters in one web piece

CHINESE = {  # id: (original file, new family name, cut into pieces for web pages)
    "condensed-song": ("ChillJinshuSongCompactBold.otf", "Tang Condensed Song", True),
    "woodblock-song": ("XiangcuiKesong.ttf", "Tang Woodblock Song", True),
    "heavy-brush": ("XuanZongTi.otf", "Tang Heavy Brush", True),
    "letterpress": ("HuiwenMincho.otf", "Tang Letterpress", False),
    "fangsong": ("ZhuqueFangsong.ttf", "Tang Fangsong", False),
}
VARIABLE = {
    "Alegreya": "Alegreya",
    "CrimsonPro": "Crimson Pro",
    "Cinzel": "Cinzel",
    "CormorantGaramond": "Cormorant Garamond",
    "EBGaramond": "EB Garamond",
}
UNCHANGED = [
    "SourceSerif4-Regular", "SourceSerif4-Bold", "KaushanScript-Regular", "Lato-Light", "Lato-Bold", "InstrumentSerif-Regular",
    "Caudex-Regular", "Caudex-Bold", "QuattrocentoSans-Regular", "QuattrocentoSans-Bold",
]
LATIN = [*range(0x20, 0x7F), *range(0xA0, 0x180), 0x2BC, *range(0x2010, 0x2028), 0x2030, 0x2039, 0x203A, 0x20AC, 0x2122, 0x2212]
PUNCTUATION = [*range(0x3000, 0x3020), *range(0xFF01, 0xFF5F), 0xB7, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026]


def table(encoding, high, low):
    characters = []
    for first in high:
        for second in low:
            try:
                characters.append(ord(bytes([first, second]).decode(encoding)))
            except UnicodeDecodeError:
                pass
    return characters


def common_chinese():
    """Punctuation, then characters by how often they are used, so that a page needs few pieces."""
    import jieba
    simplified = table("gb2312", range(0xB0, 0xF8), range(0xA1, 0xFF))
    traditional = table("big5", range(0xA4, 0xC7), [*range(0x40, 0x7F), *range(0xA1, 0xFF)])
    count = Counter()
    with jieba.get_dict_file() as words:
        for line in words:
            word, times = line.decode("utf-8").split()[:2]
            for character in word:
                count[ord(character)] += int(times)
    characters = dict.fromkeys(simplified + [c for c in traditional if 0x4E00 <= c <= 0x9FFF])
    return PUNCTUATION + sorted(characters, key=lambda c: -count[c])


def borrowed(font, characters):
    """Characters that XuanZongTi fills in with plain Song shapes, which have many straight lines."""
    glyphs, names, found = font.getGlyphSet(), font.getBestCmap(), set()
    for character in characters:
        if character in names and character >= 0x4E00:
            pen = RecordingPen()
            glyphs[names[character]].draw(pen)
            steps = [step for step, _ in pen.value]
            if steps.count("lineTo") > 0.25 * steps.count("curveTo"):
                found.add(character)
    return found


def cut(path, characters):
    options = subset.Options(layout_features=["kern", "liga", "locl", "vert", "ccmp"], hinting=False, notdef_outline=True)
    options.name_IDs = [0, 13, 14]
    font = subset.load_font(str(path), options)
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=characters)
    subsetter.subset(font)
    return font


def rename(font, family, style="Regular"):
    names = font["name"]
    names.names = [record for record in names.names if record.nameID in (0, 13, 14)]
    post = family.replace(" ", "") + "-" + style
    for number, text in {1: family, 2: style, 3: post, 4: f"{family} {style}", 6: post}.items():
        names.setName(text, number, 3, 1, 0x409)
    font["OS/2"].usWeightClass = 700 if style == "Bold" else 400
    if "CFF " in font:
        top = font["CFF "].cff
        top.fontNames[0] = post
        top[0].FamilyName, top[0].FullName = family, f"{family} {style}"


def unicode_range(characters):
    return ",".join(f"U+{character:X}" for character in characters)


def build_chinese(source):
    PRINT.mkdir(exist_ok=True)
    everything = common_chinese()
    for name, (file, family, web) in CHINESE.items():
        path = source / file
        original = TTFont(path)
        characters = [c for c in everything if c in original.getBestCmap()]
        if name == "heavy-brush":
            missing = borrowed(original, characters)
            characters = [c for c in characters if c not in missing]
        font = cut(path, characters)
        rename(font, family)
        suffix = ".otf" if "CFF " in font else ".ttf"
        full = source / (family.replace(" ", "") + suffix)
        font.save(full)
        with zipfile.ZipFile(PRINT / f"{name}.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            archive.write(full, full.name)
        print(f"{name}: {len(characters)} characters, {(PRINT / f'{name}.zip').stat().st_size / 1e6:.1f} MB")
        if not web:
            continue
        folder = WEB / name
        folder.mkdir(parents=True, exist_ok=True)
        size = 0
        for number, start in enumerate(range(0, len(characters), PIECE), 1):
            piece = characters[start : start + PIECE]
            font = cut(full, piece)
            rename(font, family)
            font.flavor = "woff2"
            font.save(folder / f"{number:02}.woff2")
            size += (folder / f"{number:02}.woff2").stat().st_size
            (folder / f"{number:02}.css").write_text(
                f'@font-face {{ font-family: "{family}"; font-display: swap; '
                f'src: url("{number:02}.woff2") format("woff2"); unicode-range: {unicode_range(piece)}; }}\n'
            )
        print(f"  web: {number} pieces, {size / 1e6:.1f} MB")


def build_english(source):
    WEB.mkdir(parents=True, exist_ok=True)
    for file in UNCHANGED:
        (WEB / f"{file}.ttf").write_bytes((source / f"{file}.ttf").read_bytes())
    for file, family in VARIABLE.items():
        for style, weight in (("Regular", 400), ("Bold", 700)):
            font = TTFont(source / f"{file}-VF.ttf")
            place = {axis.axisTag: weight if axis.axisTag == "wght" else axis.defaultValue for axis in font["fvar"].axes}
            instancer.instantiateVariableFont(font, place, inplace=True)
            path = WEB / f"{file}-{style}.ttf"
            font.save(path)
            font = cut(path, LATIN)
            rename(font, family, style)
            font.save(path)
    font = cut(source / "YujiBoku-Regular.ttf", LATIN)  # leave out its Japanese characters
    rename(font, "Yuji Boku")
    font.save(WEB / "YujiBoku-Regular.ttf")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    build_english(folder)
    build_chinese(folder)
