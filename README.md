# Tang Dynasty Quarto template

Quarto slides, websites and PDF documents in Tang and Song dynasty colors and art, for English and Chinese content.

## Use it

You need [Quarto](https://quarto.org/docs/get-started/) 1.6 or later.

```bash
# Start a new presentation
quarto use template skysheng7/tang-dynasty-quarto-template

# Or add the format to a project you already have
quarto add skysheng7/tang-dynasty-quarto-template
```

Then choose a palette at the top of your `.qmd` file:

```yaml
format:
  tang-revealjs:
    palette: chang-an-ye-yan
    decoration: ornate
    depth: 3d
```

## Websites, PDFs, books and dashboards

The same settings work in other outputs. Only the format name changes:

| Output | Format |
|---|---|
| Slides | `tang-revealjs` |
| Website, single web page or online book | `tang-html` |
| PDF document | `tang-typst` |
| Dashboard | `tang-dashboard` (colors only, no artwork) |

For a website, add the format to your project and use it in `_quarto.yml`:

```yaml
project:
  type: website

format:
  tang-html:
    palette: bi-tan-ming-cui
    decoration: ornate
    depth: 3d
```

Any page can choose its own palette in its own header. Add `cover: true` to the header of your home page for a tall title with large artwork.

PDFs are made with Typst, which comes with Quarto, so there is nothing else to install. `cover: true` puts the title on a page of its own. Light palettes are the best choice for printing, because dark ones fill the whole page with ink.

There are two examples to copy from:

- **Website:** run `quarto preview examples/website`.
- **PDF:** run `quarto preview examples/document/document.qmd`.

## Settings

| Setting | Values | Default |
|---|---|---|
| `palette` | Any of the 127 palette names | `bi-tan-ming-cui` |
| `decoration` | `simple` uses color only. `ornate` adds artwork. | `simple` |
| `depth` | `2d` is a painted illustration. `3d` looks like layered paper relief. Used with `ornate`. | `2d` |
| `dynasty` | `tang` or `song` artwork. Used with `ornate`. | The dynasty of the palette, or `tang` for general palettes |
| `seal` | One, two or four characters for the red seal on the `ornate` title, or `false` for no seal. | `大唐` or `大宋` |
| `cover` | `true` gives a web page a tall title, or a PDF a title page. | `false` |
| `chinese-font`, `english-font` | Fonts for titles and headings. See [Fonts](#fonts). | A font on the computer |
| `chinese-text-font`, `english-text-font` | Fonts for body text. | A font on the computer |
| `web-fonts` | `true` downloads the fonts from jsDelivr when the slides or pages open. `false` uses fonts already on the computer. | `false` |

All the usual Quarto options for [slides](https://quarto.org/docs/reference/formats/presentations/revealjs.html), [web pages](https://quarto.org/docs/reference/formats/html.html) and [PDFs](https://quarto.org/docs/reference/formats/typst.html) work too.

## Artwork

![Eight Tang and Song palettes with their title paintings](docs/artwork.png)

Each ornate palette has a title painting and a companion for section slides. The same palette colors the paper, distant scenery, foreground, seal and border. Tang clouds and ribbons stretch along the lower edge. Song landscapes leave open water and mist around the title.

| Subject | Try this palette | Reference from `images_examples` |
|---|---|---|
| 宝相花 · Baoxiang | `bao-xiang-qiu-lan` | IMG_5536 and the carved flower in IMG_5535 |
| 骏马 · Horse and ribbons | `sheng-tang-jun-ma` | IMG_5521 and IMG_5421 |
| 宫阙 · Palace gate | `chang-an-ye-yan` | IMG_5564 |
| 牡丹 · Peony | `yan-zhi-gong-hua` | Tang silk and peony series |
| 山水 · Landscape | `qian-li-jiang-shan` | IMG_397201303 and the paper relief in IMG_5706 |
| 梅枝 · Flowering plum | `yan-zhi-yue-bai` | IMG_5571 |
| 瑞鹤 · Crane | `rui-he-tu` | IMG_5565 |
| 荷塘 · Lotus | `he-tang` | Lotus pink and leaf green in the Song palettes |

## Palettes

There are 127 palettes: 62 Tang, 40 Song and 25 general ones that belong to neither. Open `docs/index.html` in a browser to see each one with its artwork, in simple, 2D and 3D, and copy its name.

103 were collected from reference images and 24 are new mixes of the collected colors. `palettes/THEMES.md` lists them, along with the ones left out for being too similar.

A few to start with:

| Name | Chinese | English | Dynasty | Look |
|---|---|---|---|---|
| `chang-an-ye-yan` | 长安夜宴 | Night Banquet in Chang'an | Tang | Dark |
| `da-ming-gong-que` | 大明宫阙 | Daming Palace | Tang | Vivid |
| `ta-xue-xun-mei` | 踏雪寻梅 | Seeking Plum Blossoms in Snow | Tang | Light |
| `bi-tan-ming-cui` | 碧潭鸣翠 | Jade Pool & Verdant Peaks | Song | Light |
| `mo-hong-ying-sha` | 墨红映砂 | Ink Red on Sand | Song | Light |
| `xing-he-ye-du` | 星河夜渡 | Crossing the Starry River | Song | Dark |

Some shades are lightened or darkened so that text stays readable. The bands on the `simple` title slide show the original colors.

## Add a palette

1. Add your colors to `palettes/mixes.json`. Set `scheme` to `light`, `dark` or `vivid` (a colored title slide), and `dynasty` to `tang`, `song` or `general`.
2. Run these from the repo folder:

```bash
python scripts/build_themes.py     # decides which color does which job
python scripts/check_palettes.py   # checks that text is readable
python scripts/build_gallery.py    # updates docs/index.html
```

To choose the jobs yourself, add the palette to `palettes/tuned_roles.json`.

## Change the artwork

The illustrations are original AI-generated interpretations of the references. The template ships the cutouts and SVG layouts. It does not need the reference photos or a generation tool to render.

In [the motifs folder](_extensions/tang/motifs), edit `subjects.json` to pair a palette with a painting. In `scenes.json`, each title subject maps to a companion for section slides. A new palette or an incompatible dynasty override uses that dynasty’s default.

[painting.lua](_extensions/tang/painting.lua) maps pigment colors to palette swatches at render time. It rewrites the color table of each indexed PNG, keeping transparency, brushwork and relief shading. In `paintings/`, the `tang-*` and `song-*` files are full-width 16∶9 scrolls. Mountains use the Song scroll alone. Other subjects use square, transparent foregrounds. Export replacements as indexed PNGs with the same `-2d.png` and `-3d.png` names. Run `python scripts/build_gallery.py` with Quarto installed to refresh the [gallery](docs/index.html).

## Fonts

Choose the Chinese and English fonts separately, for titles and for body text:

```yaml
format:
  tang-revealjs:
    chinese-font: heavy-brush
    english-font: cinzel
    chinese-text-font: fangsong
    english-text-font: alegreya
```

Open `docs/fonts.html` in a browser to see every font, try combinations and copy the lines. All four settings are optional, and they work in slides, web pages and PDFs.

- **Chinese:** `brush-kai`, `clean-kai`, `fangsong`, `song`, `condensed-song`, `woodblock-song`, `letterpress`, `heavy-brush`, `running`, `clerical`, `wei-stele`
- **English:** `eb-garamond`, `source-serif`, `crimson-pro`, `alegreya`, `caudex`, `cormorant-garamond`, `instrument-serif`, `cinzel`, `lato-light`, `quattrocento-sans`, `kaushan-script`, `yuji-boku`

A few things to know:

- `clerical` and `wei-stele` use fonts that some computers already have, because there is no free one to include. Without them, they look like `brush-kai`.
- `brush-kai`, `running` and `fangsong` lack many traditional characters. Another font fills those in.
- Slides and web pages load most fonts from the internet when they open.
- The first PDF with a Chinese font may need the internet, to download that font once.

Without these settings, Chinese headings use a Kai font, Chinese body text uses a Song font, and both come from the computer. In slides and web pages, `web-fonts: true` makes these LXGW WenKai and Noto Serif SC, with EB Garamond and Source Serif 4 for English.

All the fonts can be shared freely. `fonts/README.md` lists their sources and licenses.
