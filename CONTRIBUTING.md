# Contributing to Tang & Song for Quarto

Please follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Fix a typo or report a bug

Small corrections can go straight to a pull request. Edit the source file, such as [template.qmd](template.qmd) or [document.qmd](examples/document/document.qmd). The next render will overwrite edits to generated HTML and PDFs.

For larger changes, [open an issue](https://github.com/skysheng7/quarto-tang-song/issues/new) first so we can agree on the approach. For a bug, include a minimal Quarto example, your operating system, the output of `quarto --version`, and what you expected to see. A screenshot helps with layout and typography.

## Set up a local copy

Fork the repository, clone your fork and create a branch from `main`. Install [Quarto](https://quarto.org/docs/get-started/) and Python 3. Run commands from the repository root.

```sh
git switch -c my-change
quarto render template.qmd
```

For website or PDF changes, render the relevant example too.

```sh
quarto render examples/website
quarto render examples/document/document.qmd
```

## Work on palettes and artwork

- Give each palette a unique four-character Chinese name in a classical style, an English title and a hyphenated pinyin ID. Choose an original title independent of any reference image.
- Edit the [palette sources](palettes/) and follow the [rebuild guide](scripts/README.md#add-a-palette). Include regenerated files and check both artwork depths.
- Use artwork you have permission to share. Include credits and license details. Keep private reference images out of the repository.

## Submit a pull request

Run the [relevant build steps](scripts/README.md#rebuild-locally), then check your changes.

```sh
python3 scripts/check_palettes.py
python3 scripts/check_tutorial.py
git diff --check
```

Open a pull request against `main`. Explain the change, link the issue and list the checks you ran. Include before-and-after screenshots for visual changes. Wait for the build to pass and address review comments.

## Attribution

Adapted from the [dplyr contributing guidelines](https://github.com/tidyverse/dplyr/blob/master/.github/CONTRIBUTING.md).
