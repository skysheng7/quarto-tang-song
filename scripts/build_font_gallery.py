"""Show every font choice on one page, with a preview of any combination.

Run from the repo root: python scripts/build_font_gallery.py
Writes docs/fonts.html. Only the letters shown on the page are stored in it.
Needs: pip install fonttools brotli
"""

import base64
import io
import json
import zipfile
from html import escape
from pathlib import Path
from urllib.request import urlopen

from fontTools import subset

ROOT = Path(__file__).parent.parent
FONTS = ROOT / "_extensions" / "tang" / "fonts"
OUTPUT = ROOT / "docs" / "fonts.html"

CHINESE_TITLE = "月影摇茶"
CHINESE_TEXT = "石青与石绿是青绿山水画的主要颜色。"
ENGLISH_TITLE = "Moonlit Brew"
ENGLISH_TEXT = "Azurite and malachite give the hills their blue and green."
LETTERS = "".join(map(chr, range(32, 127))) + "’“”"

STYLE = """
body { margin: 0; padding: 2.5rem clamp(1rem, 4vw, 4rem); background: #fff; color: #222; font: 16px/1.5 system-ui, sans-serif; }
h1 { margin: 0; font-weight: 500; font-size: 2rem; }
h2 { margin: 2.5rem 0 1rem; font-weight: 500; font-size: 1.5rem; }
p { max-width: 42rem; }
a { color: #8a2f2a; }
code, button, pre, select { font: 13px ui-monospace, Menlo, Consolas, monospace; }
.mix { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap: 1.5rem; }
.sample { padding: 2rem; background: #efe7da; color: #5e2f2f; }
.sample b { display: block; font-weight: 400; font-size: 2.6rem; line-height: 1.25; }
.sample p { margin: 1rem 0 0; font-size: 1.15rem; line-height: 1.7; }
label { display: grid; grid-template-columns: 9rem 1fr; align-items: center; margin-bottom: .5rem; }
select { padding: .4rem; min-width: 0; }
pre { margin: 1rem 0 .5rem; padding: 1rem; background: #f5f3ef; overflow: auto; }
button { cursor: pointer; border: 1px solid #bbb; background: #fff; color: #222; padding: .4rem .7rem; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr)); gap: 1.5rem; }
article { border: 1px solid #ddd; padding: 1.25rem; }
article b { display: block; font-weight: 400; font-size: 2.4rem; line-height: 1.3; }
article p { margin: .5rem 0 1rem; font-size: 1.1rem; }
article small { display: block; margin-top: .6rem; color: #666; }
""".strip()

SCRIPT = """
const choices = [...document.querySelectorAll("select")];
const family = name => name ? `"show-${name}"` : "serif";

function show() {
  const pick = Object.fromEntries(choices.map(c => [c.name, c.value]));
  title.style.fontFamily = [family(pick["english-font"]), family(pick["chinese-font"]), "serif"].join();
  text.style.fontFamily = [family(pick["english-text-font"]), family(pick["chinese-text-font"]), "serif"].join();
  lines.textContent = choices.filter(c => c.value).map(c => `    ${c.name}: ${c.value}`).join("\\n");
}
function copy(button, words) {
  const before = button.textContent;
  navigator.clipboard.writeText(words).then(() => {
    button.textContent = "Copied";
    setTimeout(() => button.textContent = before, 1200);
  });
}
choices.forEach(c => c.addEventListener("change", show));
document.querySelectorAll("article button").forEach(b => b.addEventListener("click", () => copy(b, b.textContent)));
document.getElementById("copy").addEventListener("click", e => copy(e.target, lines.textContent));
show();
""".strip()


def font_bytes(font):
    """Read the regular style of a font, from this repo if it is here."""
    first = font["print"][0]
    if isinstance(first, str):
        return (FONTS / first).read_bytes()
    if (FONTS / first["file"]).exists():
        return (FONTS / first["file"]).read_bytes()
    if "zip" in first:
        with zipfile.ZipFile(ROOT / "fonts" / first["zip"]) as archive:
            return archive.read(first["file"])
    return urlopen(first["url"]).read()


def font_face(name, font, characters):
    """Keep only the characters on this page, and put them in the page itself."""
    options = subset.Options(flavor="woff2", layout_features=["kern", "liga"], notdef_outline=True)
    loaded = subset.load_font(io.BytesIO(font_bytes(font)), options)
    small = subset.Subsetter(options)
    small.populate(text=characters)
    small.subset(loaded)
    out = io.BytesIO()
    subset.save_font(loaded, out, options)
    data = base64.b64encode(out.getvalue()).decode()
    return f'@font-face {{ font-family: "show-{name}"; src: url("data:font/woff2;base64,{data}"); }}'


def chinese_card(name, font):
    note = f"Best for {font['best_for']}. Pairs well with {font['pair']}."
    families = f"'show-{name}'"
    if "computer" in font:
        own = [family for families in font["computer"].values() for family in families]
        families = ", ".join(f"'{family}'" for family in own) + f", 'show-{font['like']}'"
        note += f" Uses {' or '.join(own)} from the reader's computer. Without them it looks like {font['like']}."
    return card(name, f"{font['label']} {font['label_zh']}", families, CHINESE_TITLE, CHINESE_TEXT, note)


def card(name, label, families, title, text, note):
    return f"""<article><div style="font-family: {families}, serif"><b>{title}</b><p>{text}</p></div>
<button>{name}</button> {escape(label)}<small>{escape(note)}</small></article>"""


def menu(setting, fonts, chosen):
    options = "".join(f'<option{" selected" if name == chosen else ""}>{name}</option>' for name in fonts)
    return f'<label>{setting}<select name="{setting}">{options}</select></label>'


def main():
    fonts = json.loads((FONTS.parent / "fonts.json").read_text(encoding="utf-8"))
    chinese, english = fonts["chinese"], fonts["english"]
    faces = [font_face(name, font, CHINESE_TITLE + CHINESE_TEXT)
             for name, font in chinese.items() if "print" in font]
    faces += [font_face(name, font, LETTERS) for name, font in english.items()]
    for name, font in chinese.items():
        if "like" in font:  # in the preview, too, show the reader's own font if there is one
            local = ", ".join(f'local("{family}")' for own in font["computer"].values() for family in own)
            stand_in = next(face for face in faces if f'"show-{font["like"]}"' in face)
            faces.append(stand_in.replace(f'"show-{font["like"]}"; src: ', f'"show-{name}"; src: {local}, '))
    chinese_cards = "\n".join(chinese_card(name, font) for name, font in chinese.items())
    english_cards = "\n".join(
        card(name, font["label"], f"'show-{name}'", ENGLISH_TITLE, ENGLISH_TEXT, f"Best for {font['best_for']}.")
        for name, font in english.items())
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tang and Song template fonts</title>
<style>{chr(10).join(faces)}
{STYLE}</style>
</head>
<body>
<a href="index.html">← Back to the tutorial</a><h1>Fonts</h1>
<p>Choose one font for Chinese and one for English, for titles and for body text. All four settings are optional and work in slides, web pages and PDFs. See also the <a href="palettes.html">palettes</a>.</p>
<h2>Try a combination</h2>
<div class="mix">
<div class="sample"><b id="title">{ENGLISH_TITLE}<br>{CHINESE_TITLE}</b><p id="text">{ENGLISH_TEXT} {CHINESE_TEXT}</p></div>
<div>{menu("chinese-font", chinese, "clean-kai")}{menu("english-font", english, "eb-garamond")}
{menu("chinese-text-font", chinese, "song")}{menu("english-text-font", english, "source-serif")}
<pre id="lines"></pre><button id="copy">Copy these lines</button></div>
</div>
<h2>Chinese fonts</h2>
<div class="cards">
{chinese_cards}
</div>
<h2>English fonts</h2>
<div class="cards">
{english_cards}
</div>
<script>{SCRIPT}</script>
</body>
</html>
"""
    OUTPUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} with {len(chinese)} Chinese and {len(english)} English fonts")


if __name__ == "__main__":
    main()
