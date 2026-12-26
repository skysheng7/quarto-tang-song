"""The header, footer and styles that the palette and font galleries share with docs/index.html."""

STYLE = """
nav a[aria-current] { color: var(--red); font-weight: 600; }
main h2 { font-size: 32px; margin: 44px 0 10px; }
main p { max-width: 66ch; }
.cards { display: grid; margin-top: 20px; }
main button { font: 13px/1.35 var(--clerical), ui-monospace, Menlo, Consolas, monospace; padding: 7px 10px; }
""".strip()


def page(name, heading, intro, style, content):
    """Return a whole page. `name` is the file name without .html."""
    links = "".join(
        f'<a href="{key}.html"{" aria-current=page" if key == name else ""}>{label}</a>'
        for key, label in [("palettes", "Palettes"), ("fonts", "Fonts")])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name.title()} · Tang &amp; Song</title>
<link rel="stylesheet" href="studio.css">
<style>
{STYLE}
{style}
</style>
</head>
<body>
<header><nav class="wrap">
<a class="brand" href="index.html"><span lang="zh">唐宋</span>Tang &amp; Song</a>
<a href="index.html#start">Quick start</a><a href="index.html#images">Your images</a>{links}<a href="deck/">Sample slides</a>
<a href="https://github.com/skysheng7/quarto-tang-song">GitHub ↗</a>
</nav></header>
<main class="wrap">
<div class="intro"><div><p class="eyebrow">QUARTO TEMPLATE &nbsp; / &nbsp; 唐宋风格</p>
<h1>{heading}</h1>
<p>{intro}</p></div></div>
{content}
</main>
<footer class="wrap"><span>Tang &amp; Song · Quarto</span><a href="assets/vendor/credits.txt">Credits &amp; licenses</a><a href="#">Back to top ↑</a></footer>
</body>
</html>
"""
