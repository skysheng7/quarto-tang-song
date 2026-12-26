"""Show every font choice on one page, with a preview of any combination.

Run from the repo root: python scripts/build_font_gallery.py
Writes docs/fonts.html. Only the letters shown on the page are stored in it.
Needs: pip install fonttools brotli
"""

import base64
import io
import json
import time
import zipfile
from html import escape
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from fontTools import subset

from gallery_page import page

ROOT = Path(__file__).parent.parent
FONTS = ROOT / "_extensions" / "tang" / "fonts"
OUTPUT = ROOT / "docs" / "fonts.html"

CHINESE_TITLE = "月影摇茶"
CHINESE_TEXT = "石青与石绿是青绿山水画的主要颜色。"
ENGLISH_TITLE = "Moonlit Brew"
ENGLISH_TEXT = "Azurite and malachite give the hills their blue and green."
LETTERS = "".join(map(chr, range(32, 127))) + "’“”"

STYLE = """
.mix { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap: 24px; margin-top: 20px; }
.sample { padding: 32px; background: #482911; color: #EFE6DD; border-radius: 5px; box-shadow: 0 6px 20px #38230d12; }
.sample b { display: block; font-weight: 400; font-size: 42px; line-height: 1.25; }
.sample p { margin: 16px 0 0; font-size: 18px; line-height: 1.7; color: inherit; }
label { display: grid; grid-template-columns: 9rem 1fr; align-items: center; margin-bottom: 8px; }
select { margin: 0; min-width: 0; }
pre { margin: 16px 0 8px; }
.cards { grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr)); gap: 24px; }
article { background: #fffefa; border: 1px solid var(--line); border-radius: 10px; padding: 20px; }
article b { display: block; font-weight: 400; font-size: 38px; line-height: 1.3; }
article p { margin: 8px 0 16px; font-size: 17px; color: inherit; }
article small { display: block; margin-top: 10px; }
""".strip()

SCRIPT = """
const choices = [...document.querySelectorAll("select")];
// Each card lists its fonts, with any from the reader's computer first.
const families = Object.fromEntries([...document.querySelectorAll("article")].map(card =>
  [card.querySelector("button").textContent, card.querySelector("div").style.fontFamily.replace(/, serif$/, "")]));
const family = name => families[name];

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


def download(url, waits=(2, 5, 15, 30, 60)):
    """Fetch a file. The font server is sometimes too busy, so wait and try again."""
    for wait in (*waits, None):
        try:
            with urlopen(url, timeout=60) as response:
                return response.read()
        except (OSError, HTTPException) as error:
            missing = isinstance(error, HTTPError) and error.code < 500 and error.code not in (408, 429)
            if wait is None or missing:
                raise
            print(f"{url}: {error}. Trying again in {wait} seconds.", flush=True)
            time.sleep(wait)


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
    data = download(first["url"])
    # Keep it where PDFs look for it too. Git ignores these files.
    part = FONTS / (first["file"] + ".part")
    part.write_bytes(data)
    part.replace(FONTS / first["file"])
    return data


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
        if name == "clerical":
            families = "Clerical, ClericalWeb"  # the same faces as the rest of the site, from studio.css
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
    chinese_cards = "\n".join(chinese_card(name, font) for name, font in chinese.items())
    english_cards = "\n".join(
        card(name, font["label"], f"'show-{name}'", ENGLISH_TITLE, ENGLISH_TEXT, f"Best for {font['best_for']}.")
        for name, font in english.items())
    content = f"""<h2>Try a combination</h2>
<div class="mix">
<div class="sample"><b id="title">{ENGLISH_TITLE}<br>{CHINESE_TITLE}</b><p id="text">{ENGLISH_TEXT} {CHINESE_TEXT}</p></div>
<div>{menu("chinese-font", chinese, "clerical")}{menu("english-font", english, "alegreya")}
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
<script>{SCRIPT}</script>"""
    intro = "Choose one font for Chinese and one for English, for titles and for body text. All four settings are optional and work in slides, web pages and PDFs."
    style = "\n".join(faces) + "\n" + STYLE
    OUTPUT.write_text(page("fonts", "Fonts 字体", intro, style, content), encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} with {len(chinese)} Chinese and {len(english)} English fonts")


if __name__ == "__main__":
    main()
