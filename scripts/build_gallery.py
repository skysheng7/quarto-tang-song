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

ROOT = Path(__file__).parent.parent
THEMES = ROOT / "_extensions" / "tang" / "palettes.json"
MOTIFS = THEMES.parent / "motifs"
OUTPUT = ROOT / "docs" / "palettes.html"

STYLE = """
body { margin: 0; padding: 2.5rem clamp(1rem, 4vw, 4rem); background: #fff; color: #222;
  font: 16px/1.5 Palatino, "Palatino Linotype", "Songti SC", "Noto Serif SC", serif; }
h1 { margin: 0; font-weight: 500; font-size: 2rem; }
h2 { margin: 2.5rem 0 1rem; font-weight: 500; font-size: 1.5rem; }
p { max-width: 42rem; }
code, button { font: 13px ui-monospace, Menlo, Consolas, monospace; }
nav { position: sticky; top: 0; z-index: 1; display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; padding: .75rem 0; background: #fff; }
nav div { display: flex; flex-wrap: wrap; gap: .4rem; }
button { cursor: pointer; border: 1px solid #bbb; background: #fff; color: #222; padding: .4rem .7rem; }
button[aria-pressed=true] { background: #222; color: #fff; border-color: #222; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 400px), 1fr)); gap: 1.75rem 1.5rem; }
[hidden] { display: none !important; }
.pair { display: grid; grid-template-columns: 1fr 1fr; border: 1px solid #ddd; }
.slide { position: relative; aspect-ratio: 16/9; padding: 12px; box-sizing: border-box; overflow: hidden;
  font-size: 10px; line-height: 1.45; background-size: cover; background-position: right bottom;
  background-repeat: no-repeat; }
.title b { max-width: 58%; display: block; margin-top: 14px; font: 500 18px/1.2 "Kaiti SC", STKaiti, "LXGW WenKai", KaiTi, serif; }
.title span { display: block; max-width: 48%; }
.bands { position: absolute; inset: 0 0 0 auto; width: 14px; display: flex; }
.bands i { flex: 1; }
.body b { font-size: 13px; font-weight: 500; }
.box { margin-top: 5px; padding: 2px 6px; border-left: 3px solid; }
.meta { display: flex; justify-content: space-between; align-items: baseline; gap: .5rem; margin-top: .5rem; }
.meta small { color: #666; }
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
    OUTPUT.write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Tang template palettes</title>
<style>
{STYLE}
</style>
<a href="index.html">← Back to the tutorial</a>
<h1>{len(themes)} palettes 配色</h1>
<p>Each card shows a title slide and a content slide. Click a name to copy its <code>palette</code> setting.</p>
<nav>
<div id="look"><button value="simple" aria-pressed="false">Simple</button><button value="2d" aria-pressed="false">Ornate 2D</button><button value="3d" aria-pressed="true">Ornate 3D</button></div>
<div id="filter">{buttons}</div>
</nav>
<main>
{sections}
</main>
<script type="application/json" id="art">{art}</script>
<script>
{SCRIPT}
</script>
</html>
""",
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
