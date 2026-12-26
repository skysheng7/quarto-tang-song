# Tang & Song for Quarto 唐宋

Bilingual slides, websites and PDFs with 127 color palettes and artwork inspired by Tang and Song paintings.

[**Try the live preview →**](https://skysheng7.github.io/quarto-tang-song/) · [Slides](https://skysheng7.github.io/quarto-tang-song/deck/) ([source](template.qmd)) · [Website](examples/website) · [Website with your own images](examples/custom-images) · [PDF](examples/document/document.pdf)

[![Tang — Emerald Rosettes, Night Banquet in Chang’an, Moonlit Saddle, Wisteria and Apricot Rain. Song — Loquats in Night Rain and Evening Green on Stream and Hill.](docs/pairings.png)](https://skysheng7.github.io/quarto-tang-song/)

<details>
<summary><strong>See all 127 palettes</strong> · 62 Tang, 40 Song, 25 general</summary>

[Browse painted examples](https://skysheng7.github.io/quarto-tang-song/palettes.html) · [Open the full-size chart](palettes/palettes_preview.png)

[![All 127 palettes, grouped by dynasty](palettes/palettes_preview.png)](palettes/palettes_preview.png)

</details>

<details>
<summary><strong>Compare 2D paintings and 3D paper reliefs</strong></summary>

![The same palace, flower and lotus in 2D and 3D](docs/depth.png)

Set `depth: 2d` or `depth: 3d`. For color alone, use `decoration: simple`.

</details>

<details>
<summary><strong>Compare 11 Chinese and 12 English fonts</strong></summary>

[Try font combinations](https://skysheng7.github.io/quarto-tang-song/fonts.html)

![Chinese and English font samples with their Quarto setting names](docs/typefaces.png)

The defaults pair clerical script (隶书) with Alegreya for headings, and Noto Serif SC with Source Serif 4 for body text. Clerical script uses the fonts that come with macOS or Windows. Where there are none, headings use Ma Shan Zheng, a brush font.

```yaml
format:
  tang-revealjs:
    chinese-font: clerical
    english-font: alegreya
    chinese-text-font: song
    english-text-font: source-serif
```

Slides and websites load web fonts by default. Use `web-fonts: false` for bundled and installed fonts. Render PDFs online once to cache Chinese fonts. [Font sources and licenses](fonts/README.md)

</details>

## Get started

Install [Quarto 1.6 or later](https://quarto.org/docs/get-started/). To start a slide deck, run this in an empty folder.

```sh
quarto use template skysheng7/quarto-tang-song
```

For an existing project, run `quarto add skysheng7/quarto-tang-song`. Then choose a format in your `.qmd` header or `_quarto.yml`.

| Slides | Website | PDF | Dashboard |
| --- | --- | --- | --- |
| `tang-revealjs` | `tang-html` | `tang-typst` | `tang-dashboard` |

The default is **Moonlit Saddle 金鞍踏月**. Keep it or replace `palette` with any name from the chart.

```yaml
---
title: "Moonlit Saddle 金鞍踏月"
format:
  tang-revealjs:
    palette: jin-an-ta-yue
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

<details>
<summary><strong>Use your own website banner and logo</strong></summary>

[![A website with a painted banner and matching logo, in the Apricot Rain on Celadon palette](docs/own-images.png)](https://skysheng7.github.io/quarto-tang-song/?format=site&palette=xing-yu-qing-ci&look=simple&own=true)

This [example site](examples/custom-images) uses the `xing-yu-qing-ci` palette. To use your own images:

1. Put your banner and logo in a folder named `images`, beside `_quarto.yml`. A banner about 6 times as wide as it is tall works best, with the art on the right and a plain color on the left. Use a square PNG with a transparent background for the logo.

2. Name the banner in the header of each page that should show it, such as `index.qmd`.

   ```yaml
   title-block-banner: images/banner.jpg
   ```

3. Name the logo and the style sheet in `_quarto.yml`.

   ```yaml
   website:
     navbar:
       logo: images/logo.png

   format:
     tang-html:
       palette: xing-yu-qing-ci
       css: styles.css
   ```

4. Copy [styles.css](examples/custom-images/styles.css) beside `_quarto.yml`. Change the two colors at the top to suit your banner.

   ```css
   :root {
     --paper: #f7e8d8; /* the color at the left edge of your banner */
     --title: #643b32; /* title text that is easy to read on it */
   }
   ```

</details>

<details>
<summary><strong>Run Python or R code in your slides</strong></summary>

Run `quarto add r-wasm/quarto-live`, then add it to the Tang format. Cells marked `{pyodide}` or `{webr}` run in the browser, in the colors of your palette.

```yaml
format:
  tang-revealjs:
    ojs-engine: true
    filters:
      - r-wasm/live
```

</details>

[Build the tutorial or publish to GitHub Pages](scripts/README.md) · [Palette notes](palettes/THEMES.md) · [License](LICENSE)

## Contributing

[Contributing guide](CONTRIBUTING.md) · [Code of Conduct](CODE_OF_CONDUCT.md)
