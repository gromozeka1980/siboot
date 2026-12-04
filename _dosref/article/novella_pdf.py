"""Builds the illustrated Russian novella as an A5 book PDF: web/docs/siboot-novella.pdf.
Two passes: the first finds the page of every chapter, the second prints the contents with page numbers.
usage: python _dosref/article/novella_pdf.py   (needs node + playwright, pymupdf, Pillow)"""
import html, json, os, re, subprocess, sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
WEB = HERE.parent.parent / 'web'
OUT = WEB / 'docs' / 'siboot-novella.pdf'
IMG = HERE / 'novella_img'
IMG.mkdir(exist_ok=True)

nov = json.load(open(WEB / 'assets/i18n/ru/library/novella.json', encoding='utf8'))
chapters = nov['parts'][0]['chapters']

def art(src, dst, w):  # downscaled JPEG copies keep the PDF small
    p = IMG / dst
    if not p.exists():
        im = Image.open(WEB / 'assets/remake' / src).convert('RGB'); im.thumbnail((w, w)); im.save(p, quality=80)
    return 'novella_img/' + dst

cover = art('places/title.webp', 'cover.jpg', 1400)

def para(t):  # the translation keeps the original's <em> tags; everything else is text
    t = html.escape(t, quote=False).replace('&lt;em&gt;', '<em>').replace('&lt;/em&gt;', '</em>')
    return f'<p>{t}</p>'

def build(pages):
    toc = ''.join(f'<li><a href="#ch{i}"><span>{html.escape(c["title"])}</span><i></i><b>{pages[i] if pages else ""}</b></a></li>'
                  for i, c in enumerate(chapters))
    body = ''
    for i, c in enumerate(chapters):
        ill = art(f'novella/ch{i}.webp', f'ch{i}.jpg', 1100) if (WEB / f'assets/remake/novella/ch{i}.webp').exists() else ''
        body += (f'<section class="ch" id="ch{i}"><div class="num">{i + 1}</div><h2>{html.escape(c["title"])}</h2>'
                 + (f'<img class="ill" src="{ill}">' if ill else '')
                 + ''.join(para(b['p']) for b in c['blocks'] if b.get('p')) + '</section>')
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>{html.escape(nov["title"])}</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&display=swap" rel="stylesheet">
<style>
@page {{ size: A5; margin: 16mm 15mm 18mm; }}
@page :first {{ margin: 0; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; font: 10.3pt/1.55 Literata, Georgia, serif; color: #1d1a16; hyphens: auto; }}
.cover {{ height: 210mm; position: relative; background: #120f1a url({cover}) center/cover; color: #fbf3e2; break-after: page; }}
.cover::before {{ content: ''; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(10,8,16,.1) 35%, rgba(10,8,16,.88) 80%); }}
.cover .in {{ position: absolute; left: 14mm; right: 14mm; bottom: 18mm; }}
.cover .k {{ font: 600 7pt Literata, serif; letter-spacing: .28em; text-transform: uppercase; color: #e8c37a; }}
.cover h1 {{ font: 600 30pt/1.02 'Cormorant Garamond', serif; margin: 6pt 0 8pt; }}
.cover .sub {{ font: italic 13pt 'Cormorant Garamond', serif; }}
.title {{ height: 170mm; display: flex; flex-direction: column; justify-content: center; text-align: center; break-after: page; }}
.title h1 {{ font: 600 24pt/1.1 'Cormorant Garamond', serif; margin: 0 0 10pt; }}
.title .a {{ font: italic 13pt 'Cormorant Garamond', serif; }}
.title .n {{ margin-top: 30pt; font-size: 8.5pt; color: #6b6254; line-height: 1.6; }}
.toc {{ break-after: page; }}
.toc h2 {{ font: 600 20pt 'Cormorant Garamond', serif; margin: 0 0 12pt; }}
.toc ol {{ list-style: none; padding: 0; margin: 0; counter-reset: c; }}
.toc li {{ counter-increment: c; margin: 0 0 4.5pt; }}
.toc a {{ display: flex; align-items: baseline; gap: 4pt; color: inherit; text-decoration: none; }}
.toc a::before {{ content: counter(c) '.'; width: 16pt; color: #9a7a2e; }}
.toc i {{ flex: 1; border-bottom: 1px dotted #b8ad98; transform: translateY(-3pt); }}
.ch {{ break-before: page; }}
.ch .num {{ font: 600 22pt 'Cormorant Garamond', serif; letter-spacing: .05em; color: #9a7a2e; text-align: center; margin-top: 4mm; }}
.ch h2 {{ font: 600 20pt/1.1 'Cormorant Garamond', serif; text-align: center; margin: 2pt 0 10pt; }}
.ill {{ display: block; width: 100%; border-radius: 3pt; margin: 0 0 12pt; }}
p {{ margin: 0; text-indent: 1.4em; text-align: justify; orphans: 2; widows: 2; }}
h2 + p, .ill + p {{ text-indent: 0; }}
em {{ font-style: italic; }}
.end {{ text-align: center; margin-top: 18pt; font: 600 12pt 'Cormorant Garamond', serif; color: #9a7a2e; letter-spacing: .4em; }}
</style></head><body>
<div class="cover"><div class="in"><div class="k">Trust &amp; Betrayal · The Legacy of Siboot · 1987</div>
<h1>Доверие и предательство</h1><div class="sub">Наследие Сибута — повесть</div></div></div>
<div class="title"><h1>Наследие Сибута</h1><div class="a">Крис Кроуфорд</div>
<div class="n">Повесть, которая лежала в коробке с игрой «Trust &amp; Betrayal: The Legacy of Siboot»<br>(Mindscape, 1987).<br>
Перевод на русский язык и иллюстрации — веб-ремейк игры, 2026.<br>Текст © Chris Crawford.</div></div>
<div class="toc"><h2>Содержание</h2><ol>{toc}</ol></div>
{body}<div class="end">⁂</div>
</body></html>'''

def render(pages):
    page = HERE / 'novella.html'
    page.write_text(build(pages), encoding='utf8')
    subprocess.run(['node', str(HERE / 'print_book.mjs'), str(page), str(OUT)], check=True)

render(None)
import pymupdf
doc = pymupdf.open(OUT)
pages, ci = [], 0
for n, pg in enumerate(doc):
    if ci < len(chapters) and n > 2:
        text = pg.get_text()
        if f'\n{chapters[ci]["title"]}\n' in '\n' + text or text.lstrip().startswith(f'{ci + 1}\n{chapters[ci]["title"]}'):
            pages.append(n + 1); ci += 1
doc.close()
if len(pages) != len(chapters): sys.exit(f'found {len(pages)} of {len(chapters)} chapter pages: {pages}')
render(pages)
print('ok', OUT, os.path.getsize(OUT) // 1024, 'KB')
