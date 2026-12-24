"""Draw every theme on one page, so people can pick a palette by eye.

Run from the repo root: python scripts/build_gallery.py
Writes docs/palettes.html.
"""

import base64
import json
import re
import subprocess
from html import escape
from pathlib import Path

from gallery_page import page

ROOT = Path(__file__).parent.parent
THEMES = ROOT / "_extensions" / "tang" / "palettes.json"
MOTIFS = THEMES.parent / "motifs"
OUTPUT = ROOT / "docs" / "palettes.html"

STYLE = """
i { all: unset; }
.filters { position: sticky; top: 0; z-index: 1; display: flex; flex-wrap: wrap; gap: 8px 24px; padding: 12px 0; background: var(--paper); }
.filters div { display: flex; flex-wrap: wrap; gap: 6px; }
.filters button { font-family: inherit; }
.filters button[aria-pressed=true] { background: var(--red); border-color: var(--red); color: white; }
.cards { grid-template-columns: repeat(auto-fill, minmax(min(100%, 400px), 1fr)); gap: 28px 24px; }
.pair { display: grid; grid-template-columns: 1fr 1fr; border-radius: 5px; overflow: hidden; box-shadow: 0 0 0 1px var(--line), 0 6px 20px #38230d12; }
.slide { position: relative; aspect-ratio: 16/9; padding: 12px; overflow: hidden;
  font: 10px/1.45 Palatino, "Palatino Linotype", "Songti SC", "Noto Serif SC", serif;
  background-size: cover; background-position: right bottom; background-repeat: no-repeat; }
.title b { max-width: 58%; display: block; margin-top: 14px; font: 400 18px/1.2 var(--book); }
.title span { display: block; max-width: 48%; font: 12px/1.25 var(--book); margin-top: 3px; }
.bands { position: absolute; inset: 0 0 0 auto; width: 14px; display: flex; }
.bands i { flex: 1; }
.body b { font: 400 14px/1.4 var(--book); }
.box { margin-top: 5px; padding: 2px 6px; border-left: 3px solid; }
.meta { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-top: 10px; }
.meta a { text-decoration: none; font-size: 14px; }
.meta a:hover { text-decoration: underline; }
""".strip()

SCRIPT = """
const art = JSON.parse(document.getElementById("art").textContent);
const cards = [...document.querySelectorAll("article")];
let look = "3d";

// Fill the title drawing with this card's colors, as the template does.
function paint(card) {
  const slide = card.querySelector(".title");
  card.querySelector(".bands").hidden = look !== "simple";
  if (look === "simple") { slide.style.backgroundImage = "none"; return; }
  const key = card.querySelector("button").value + look;
  const drawing = art.cards[key].replace(/{{([a-z0-9-]+)}}/g, (_, id) => art.images[id]);
  slide.style.backgroundImage = `url("data:image/svg+xml,${encodeURIComponent(drawing)}")`;
}

// Only draw cards that are on screen.
const visible = new Set();
const watcher = new IntersectionObserver(entries => entries.forEach(({ target, isIntersecting }) => {
  if (isIntersecting) { visible.add(target); paint(target); } else { visible.delete(target); target.querySelector(".title").style.backgroundImage = "none"; }
}), { rootMargin: "300px" });
cards.forEach(card => watcher.observe(card));

function press(button) {
  button.parentElement.querySelectorAll("button").forEach(other => other.setAttribute("aria-pressed", other === button));
}
document.querySelectorAll("#look button").forEach(button => button.onclick = () => {
  press(button);
  look = button.value;
  visible.forEach(paint);
});
document.querySelectorAll("#filter button").forEach(button => button.onclick = () => {
  press(button);
  cards.forEach(card => card.hidden = !(card.dataset.tags + " all").split(" ").includes(button.value));
  document.querySelectorAll("main section").forEach(section =>
    section.hidden = !section.querySelector("article:not([hidden])"));
});
document.querySelectorAll("article button").forEach(button => button.onclick = async () => {
  await navigator.clipboard.writeText("palette: " + button.value);
  button.textContent = "Copied";
  setTimeout(() => button.textContent = button.value, 1200);
});
""".strip()

SECTIONS = [
    ("tang", "Tang 唐", "Tang artwork by default."),
    ("song", "Song 宋", "Song artwork by default."),
    ("general", "General 通用", "From neither dynasty. Tang artwork by default; add <code>dynasty: song</code> for Song."),
]


SUBJECTS = json.loads((MOTIFS / "subjects.json").read_text())
SCENES = json.loads((MOTIFS / "scenes.json").read_text())
def gallery_art():
    """Store shared image pixels once, with a small color table per card."""
    cards = json.loads(subprocess.check_output(["quarto", "run", "scripts/gallery_art.lua"], cwd=ROOT))
    images = {}

    def pack(match):
        header, key = bytes.fromhex(match[1]), match[2]
        if key not in images:
            png = (MOTIFS / "paintings" / f"{key}.png").read_bytes()
            images[key] = base64.b64encode(png[len(header):]).decode()
        return base64.b64encode(header).decode() + "{{" + key + "}}"

    return {"images": images, "cards": {
        name: re.sub(r"(?<=base64,)([a-f0-9]+){{([a-z0-9-]+)}}", pack, svg)
        for name, svg in cards.items()
    }}


def card(name, theme):
    r = theme["roles"]
    bands = "".join(
        f'<i style="background:{color}"></i>'
        for color in theme["colors"]
        if color.upper() != r["title-bg"].upper()
    )
    origin = "New mix" if theme["origin"] == "mixed" else "Collected"
    collection = SCENES["song" if theme["dynasty"] == "song" else "tang"]
    art = SUBJECTS.get(name, collection["default"])
    return f"""<article data-tags="{theme['origin']} {theme['scheme']}" data-art="{art}">
<div class="pair">
<div class="slide title" style="background-color:{r['title-bg']};color:{r['title-text']}">
<b>{escape(theme['name_zh'])}</b><span>{escape(theme['name_en'])}</span><div class="bands">{bands}</div></div>
<div class="slide body" style="background:{r['bg']};color:{r['text']}">
<b style="color:{r['heading']}">Heading 标题</b><br>Text and a <u style="color:{r['link']}">link</u>
<div class="box" style="background:{r['panel']};border-color:{r['accent']}">Callout 提示</div>
<div class="box" style="background:{r['section-bg']};color:{r['section-text']};border-color:{r['section-bg']}">Section 章节</div></div>
</div>
<div class="meta"><button value="{name}">{name}</button><a href="index.html?palette={name}">Try palette →</a></div>
</article>"""


def main():
    themes = json.loads(THEMES.read_text(encoding="utf-8"))
    filters = [
        ("all", "All"),
        ("collected", "Collected"),
        ("mixed", "New mixes"),
        ("light", "Light"),
        ("dark", "Dark"),
        ("vivid", "Vivid"),
    ]
    buttons = "".join(
        f'<button value="{value}" aria-pressed="{str(value == "all").lower()}">{label}</button>'
        for value, label in filters
    )
    sections = ""
    for dynasty, heading, note in SECTIONS:
        cards = [card(name, theme) for name, theme in themes.items() if theme["dynasty"] == dynasty]
        sections += (
            f"<section><h2>{heading} ({len(cards)})</h2><p>{note}</p>"
            '<div class="cards">' + "\n".join(cards) + "</div></section>\n"
        )
    art = json.dumps(gallery_art()).replace("</", "<\\/")
    OUTPUT.parent.mkdir(exist_ok=True)
    content = f"""<div class="filters">
<div id="look"><button value="simple" aria-pressed="false">Simple</button><button value="2d" aria-pressed="false">2D painting</button><button value="3d" aria-pressed="true">3D relief</button></div>
<div id="filter">{buttons}</div>
</div>
{sections}
<script type="application/json" id="art">{art}</script>
<script>
{SCRIPT}
</script>"""
    intro = "Each card shows a title slide and a content slide. Click a name to copy its <code>palette</code> setting."
    OUTPUT.write_text(page("palettes", f"{len(themes)} palettes 配色", intro, STYLE, content), encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
