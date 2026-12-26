# Working on Tang & Song

## Run the tutorial

From the repository root, serve the static site and open [localhost:8000](http://localhost:8000/). The browser needs HTTP to load frames, font samples and the PDF worker.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Edit [index.html](../docs/index.html), [studio.css](../docs/studio.css), [studio.js](../docs/studio.js) and [compile.js](../docs/compile.js) directly. The build writes generated files to `docs/assets/`, `docs/palettes.html` and `docs/fonts.html`.

The website and slides use Quarto-rendered sample documents with live style changes. The PDF tab loads the browser Typst compiler on demand (about 10 MB compressed). It uses the extension's Typst layout and PDF.js to show the result. [Credits](../docs/assets/vendor/credits.txt)

The banner and logo sample comes from [custom-images](../examples/custom-images). Edit it there. The build copies it to `docs/assets/own/`.

## GitHub Pages

Once per repository, select **Settings → Pages → Build and deployment → GitHub Actions**. The [Pages workflow](../.github/workflows/pages.yml) rebuilds and checks the tutorial on pull requests to `main`. Pushes to `main` also deploy the contents of `docs/`. To retry, run **Build and publish Quarto tutorial** from the Actions tab on `main`. The deployment job links to the published site.

The example projects use symbolic links outside `docs/`. See [GitHub’s publishing instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) and [custom workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Rebuild locally

Use Python 3, Quarto and an internet connection for missing fonts.

```sh
python3 -m pip install fonttools brotli
python3 scripts/build_themes.py
python3 scripts/check_palettes.py
python3 scripts/build_gallery.py
python3 scripts/build_font_gallery.py
python3 scripts/build_tutorial.py --frames --fonts
python3 scripts/check_tutorial.py
```

For artwork or palette changes, omit the two flags if the sample files and fonts are unchanged. The `--frames` option renders [the example documents](tutorial/) and the full sample deck from [template.qmd](../template.qmd). Git ignores the deck, so use this option the first time you build. The `--fonts` option generates renamed font subsets with the characters in those examples. To refresh the README screenshots and the full palette chart, install Playwright and Chromium, start the server above and run `node scripts/tutorial/previews.cjs`.

## Add a palette

1. Add a palette to [mixes.json](../palettes/mixes.json). Choose a unique four-character Chinese title, an English translation and a hyphenated pinyin ID. Use `light`, `dark` or `vivid` for the scheme and `tang`, `song` or `general` for the dynasty. General palettes use Tang by default.
2. Optionally assign colors to individual roles in [tuned_roles.json](../palettes/tuned_roles.json).
3. Choose a title subject in [subjects.json](../_extensions/tang/motifs/subjects.json). [scenes.json](../_extensions/tang/motifs/scenes.json) pairs it with a section subject.
4. Rebuild and check the contrast report. Refresh [the swatch chart](../palettes/palettes_preview.png) if you change the collection.

## Artwork

[painting.lua](../_extensions/tang/painting.lua) maps each painting's indexed PNG color table to the active palette. In [paintings](../_extensions/tang/motifs/paintings/), the `tang-*` and `song-*` files are 16∶9 scrolls. Other subjects use transparent square foregrounds. Keep the indexed format and the `-2d.png` and `-3d.png` suffixes.

The illustrations are AI-generated interpretations of the reference collection. The original reference images stay out of the repository. The older procedural drawing scripts are separate from the current build.
