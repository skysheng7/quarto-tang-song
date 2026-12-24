"""Render real Quarto documents as the tutorial's two preview frames."""
from pathlib import Path
import subprocess, tempfile, shutil

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "scripts/tutorial"
OUT = ROOT / "docs/assets"

def render(folder, file, format_name):
    source = (SOURCE / file).read_text()
    options = f"""format:
  tang-{format_name}:
    palette: sheng-tang-qi-xiang
    decoration: simple
    web-fonts: false
    embed-resources: true
    mathjax: false
    toc: false
"""
    if format_name == "revealjs":
        options += "    hash: false\n    controls: false\n    menu: false\n    transition: none\n"
    (folder/file).write_text(source.replace('---\n', '---\n'+options,1))
    (folder/'_extensions').symlink_to(ROOT/'_extensions',target_is_directory=True)
    subprocess.run(['quarto','render',file,'--quiet'],cwd=folder,check=True)
    return folder/Path(file).with_suffix('.html')

with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    shutil.copyfile(render(folder,'slides.qmd','revealjs'), OUT/'slides.html')
    site=folder/'site'
    site.mkdir()
    shutil.copyfile(SOURCE/'_quarto.yml',site/'_quarto.yml')
    render(site,'index.qmd','html')
    shutil.copyfile(site/'_site/index.html',OUT/'site.html')
