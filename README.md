# Tang & Song for Quarto 唐宋

Bilingual slides, websites and PDFs with 127 color palettes and artwork inspired by Tang and Song paintings.

[**Try High Tang Splendor 盛唐气象 →**](https://skysheng7.github.io/tang-dynasty-quarto-template/?palette=sheng-tang-qi-xiang) · [Slides](template.qmd) · [Website](examples/website) · [PDF](examples/document/document.pdf)

[![High Tang Splendor, Autumn Haze, Malachite Lotus and Pale Purple and Apricot Gold, with palette names and color swatches.](docs/pairings.png)](https://skysheng7.github.io/tang-dynasty-quarto-template/?palette=sheng-tang-qi-xiang)

<details>
<summary><strong>See all 127 palettes</strong> · 62 Tang, 40 Song, 25 general</summary>

[Browse painted examples](https://skysheng7.github.io/tang-dynasty-quarto-template/palettes.html) · [Open the full-size chart](palettes/palettes_preview.png)

[![All 127 palettes, grouped by dynasty](palettes/palettes_preview.png)](palettes/palettes_preview.png)

</details>

<details>
<summary><strong>Compare 2D paintings and 3D paper reliefs</strong></summary>

![The same palace, flower and lotus in 2D and 3D](docs/depth.png)

Set `depth: 2d` or `depth: 3d`. For color alone, use `decoration: simple`.

</details>

<details>
<summary><strong>Compare 11 Chinese and 12 English fonts</strong></summary>

[Try font combinations](https://skysheng7.github.io/tang-dynasty-quarto-template/fonts.html)

![Chinese and English font samples with their Quarto setting names](docs/typefaces.png)

The defaults pair LXGW WenKai TC with EB Garamond for headings, and Noto Serif SC with Source Serif 4 for body text.

```yaml
format:
  tang-revealjs:
    chinese-font: clean-kai
    english-font: eb-garamond
    chinese-text-font: song
    english-text-font: source-serif
```

Slides and websites load web fonts by default. Use `web-fonts: false` for bundled and installed fonts. Render PDFs online once to cache Chinese fonts. [Font sources and licenses](fonts/README.md)

</details>

## Get started

Install [Quarto 1.6 or later](https://quarto.org/docs/get-started/). To start a slide deck, run this in an empty folder.

```sh
quarto use template skysheng7/tang-dynasty-quarto-template
```

For an existing project, run `quarto add skysheng7/tang-dynasty-quarto-template`. Then choose a format in your `.qmd` header or `_quarto.yml`.

| Slides | Website | PDF | Dashboard |
| --- | --- | --- | --- |
| `tang-revealjs` | `tang-html` | `tang-typst` | `tang-dashboard` |

To recreate **High Tang Splendor 盛唐气象**, use this header. Omit the palette to use the default, Daming Palace 大明宫阙.

```yaml
---
title: "High Tang Splendor 盛唐气象"
format:
  tang-revealjs:
    palette: sheng-tang-qi-xiang
    depth: 3d
---
```

<details>
<summary><strong>Change the artwork, seal or cover</strong></summary>

| Setting | What it does |
| --- | --- |
| `dynasty: tang` or `song` | Switches the artwork without changing the palette. Omit it to follow the palette. |
| `seal: 长安` | Shows one, two or four characters. Use `false` to hide the seal. |
| `cover: true` | Adds a tall website banner or a separate PDF cover. |
| `decoration: simple` | Hides artwork. Dashboards always use colors only. |

</details>

[Build the tutorial or publish to GitHub Pages](scripts/README.md) · [Palette notes](palettes/THEMES.md) · [License](LICENSE)
