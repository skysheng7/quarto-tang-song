"""Build static preview assets. Run from the repository root with Python and Quarto."""
from pathlib import Path
import base64, io, json, os, re, shutil, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / '_extensions/tang'
OUT = ROOT / 'docs/assets'
SRC = ROOT / 'scripts/tutorial'

def make_fonts(fonts, text):
    from build_font_gallery import font_bytes
    from build_fonts import rename
    from fontTools import subset
    (OUT/'fonts').mkdir(exist_ok=True)
    for language in ('english','chinese'):
        for key, face in fonts[language].items():
            if 'like' in face:
                continue
            # Only the glyphs in the public samples. Rename modified fonts.
            options = subset.Options(hinting=False, notdef_outline=True)
            font = subset.load_font(io.BytesIO(font_bytes(face)), options)
            glyphs = subset.Subsetter(options)
            glyphs.populate(text=text if language=='chinese' else ''.join(map(chr,range(32,127)))+'’·–•')
            glyphs.subset(font)
            rename(font, 'Sample '+key.replace('-', ' ').title())
            font.save(OUT/'fonts'/f'{key}.ttf')
    for name in ['OFL.txt','README.md']:
        shutil.copyfile(ROOT/'fonts'/name,OUT/'fonts'/name)

def make_art():
    # Store one PNG pixel stream per image. Only the small indexed color tables
    # differ between palettes. Fetch just the selected palette and its paintings.
    (OUT/'art').mkdir(exist_ok=True)
    frames = json.loads(subprocess.check_output(['quarto','run','scripts/gallery_art.lua'],
                        cwd=ROOT,env=dict(os.environ,TANG_TUTORIAL='1')))
    seen = {}
    def pack(m):
        header, key = bytes.fromhex(m[1]), m[2]
        if key not in seen:
            data = (EXT/'motifs/paintings'/f'{key}.png').read_bytes()
            seen[key] = len(header)
            (OUT/'art'/f'{key}.bin').write_bytes(data[len(header):])
        assert len(header)==seen[key] and len(header)%3==0
        return base64.b64encode(header).decode()+'{{'+key+'}}'
    for name, values in frames.items():
        encoded = re.sub(r'(?<=base64,)([a-f0-9]+){{([a-z0-9-]+)}}',pack,json.dumps(values))
        (OUT/'art'/f'{name}.json').write_text(encoded)

def main():
    fonts = json.loads((EXT/'fonts.json').read_text())
    samples = {p.name:p.read_text() for p in SRC.iterdir() if p.suffix in ('.qmd','.yml')}
    if '--fonts' in sys.argv:
        make_fonts(fonts, ''.join(samples.values())+'大唐宋长安设色宮阙山水丹青')
    if '--frames' in sys.argv:
        subprocess.run([sys.executable,str(SRC/'shells.py')],check=True)
    make_art()
    shutil.copyfile(EXT/'typst-template.typ',OUT/'article.typ')
    settings = {'palettes':json.loads((EXT/'palettes.json').read_text()),'fonts':fonts,'samples':samples}
    (OUT/'catalog.json').write_text(json.dumps(settings,ensure_ascii=False,separators=(',',':')))
    print('Built previews for',len(settings['palettes']),'palettes.')

if __name__=='__main__':
    main()
