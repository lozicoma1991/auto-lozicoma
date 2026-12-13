#!/usr/bin/env python3
"""합본 MD → HTML(그림·표시 꾸밈) → node/Playwright로 PDF."""
import re, subprocess, sys, os
from markdown_it import MarkdownIt
SP = '/tmp/claude-0/s/108547347349/scratchpad'
R = '/home/user/auto-lozicoma/aether-chronicle'
MD = f'{R}/설정집/설정집_v5.2_합본.md'
PDF = f'{R}/설정집/설정집_v5.2_합본.pdf'
HTML = f'{SP}/book/book.html'
FONT = f'{SP}/relmap/node_modules/pretendard/dist/web/variable/woff2/PretendardVariable.woff2'

md = MarkdownIt('commonmark', {'html': True, 'typographer': False}).enable('table')
src = open(MD, encoding='utf-8').read()
body = md.render(src)
# 표시 꾸밈
body = body.replace('⟪글⟫〔수정여지 O번호〕', '<mark class="op">글</mark><sup class="tag">수정여지 O번호</sup>')
body = re.sub(r'⟪([^⟪⟫\n]*?)⟫〔수정여지 (O\d+)〕', r'<mark class="op">\1</mark><sup class="tag">수정여지 \2</sup>', body)
# CommonMark는 **'…'**이 처럼 문장부호 뒤 닫는 별표 다음에 한글 조사가 오면 굵게로 안 읽는다. 찍는 쪽에서만 굵게로 바꾼다(글은 그대로).
chunks = re.split(r'(<pre>.*?</pre>)', body, flags=re.S)
left = sum(len(re.findall(r'\*\*[^*<>\n]{1,120}?\*\*', c)) for c in chunks if not c.startswith('<pre>'))
body = ''.join(c if c.startswith('<pre>') else re.sub(r'\*\*([^*<>\n]{1,120}?)\*\*', r'<strong>\1</strong>', c) for c in chunks)
print('별표 굵게 고침', left, '남은 **', body.count('**'))
body = re.sub(r'〔수정여지 (O\d+)〕', r'<span class="tag">수정여지 \1</span>', body)
body = body.replace('<h2>〔수정여지〕 ', '<h2 class="opsec"><span class="tag big">수정여지</span> ')
body = body.replace('⟪글⟫〔수정여지 O번호〕', '<mark class="op">글</mark><sup class="tag">수정여지 O번호</sup>')
body = re.sub(r'<blockquote>\s*<p><span class="tag">', '<blockquote class="opq"><p><span class="tag">', body)
# 장마다 새 쪽: 맨 앞 h1 다음의 h2 중 본문 장(## 1. ~ ## 7.)과 관계도·부록
body = re.sub(r'<h2>(\d+\. )', r'<h2 class="chap">\1', body)
body = re.sub(r'<(td|th)>([^<]{1,5})</(td|th)>', r'<\1 class="nw">\2</\3>', body)
body = body.replace('<h2 class="opsec">', '<h2 class="opsec chap">').replace('<h2>부록', '<h2 class="chap">부록')
css = f"""
@font-face {{ font-family: 'Pretendard'; src: url('file://{FONT}') format('woff2'); font-weight: 100 900; }}
@page {{ size: A4; margin: 16mm 15mm 18mm 15mm; }}
html {{ font-family: 'Pretendard', sans-serif; font-size: 9.6pt; line-height: 1.62; color: #1d1d1f; word-break: keep-all; overflow-wrap: anywhere; }}
body {{ margin: 0; }}
h1 {{ font-size: 23pt; line-height: 1.25; margin: 30mm 0 4mm; letter-spacing: -0.02em; }}
p.sub {{ color: #555; font-size: 10.5pt; margin-bottom: 10mm; }}
h2 {{ font-size: 15pt; margin: 9mm 0 3mm; padding-bottom: 1.5mm; border-bottom: 1.4px solid #222; letter-spacing: -0.01em; }}
h2.chap {{ break-before: page; margin-top: 0; }}
h3 {{ font-size: 12pt; margin: 6mm 0 2mm; color: #222; }}
h4 {{ font-size: 10.6pt; margin: 4.5mm 0 1.5mm; }}
h5, h6 {{ font-size: 10pt; margin: 3.5mm 0 1mm; }}
h2, h3, h4 {{ break-after: avoid; }}
p {{ margin: 1.4mm 0; }}
ul, ol {{ margin: 1mm 0; padding-left: 6mm; }}
li {{ margin: 0.6mm 0; }}
li > p {{ margin: 0.6mm 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 2.5mm 0; font-size: 8.4pt; line-height: 1.45; }}
th, td {{ border: 0.6px solid #bbb; padding: 1.2mm 1.6mm; vertical-align: top; text-align: left; }}
.nw {{ white-space: nowrap; }}
th {{ background: #f1f1f3; font-weight: 650; }}
tr {{ break-inside: avoid; }}
code {{ font-family: 'Pretendard', monospace; background: #f3f3f5; padding: 0 1mm; border-radius: 2px; font-size: 0.93em; }}
pre {{ background: #f6f6f8; border: 0.6px solid #ddd; padding: 2.5mm 3mm; white-space: pre-wrap; font-size: 8.6pt; line-height: 1.55; border-radius: 3px; }}
pre code {{ background: none; padding: 0; }}
blockquote {{ margin: 2mm 0; padding: 1mm 3.5mm; border-left: 2.5px solid #ccc; color: #333; }}
blockquote.opq {{ border-left-color: #e0a100; background: #fffaf0; }}
hr {{ border: 0; border-top: 0.6px solid #ddd; margin: 5mm 0; }}
mark.op {{ background: #ffeaa0; padding: 0 0.4mm; border-radius: 1.5px; }}
.tag {{ display: inline-block; font-size: 6.8pt; line-height: 1.3; font-weight: 650; color: #9a5a00; border: 0.7px solid #e0a100; background: #fff6dc; border-radius: 2px; padding: 0 1mm; margin-left: 0.6mm; vertical-align: 0.25em; white-space: nowrap; }}
sup.tag {{ vertical-align: 0.45em; }}
.tag.big {{ font-size: 8.5pt; vertical-align: 0.2em; margin: 0 1.5mm 0 0; }}
.gal {{ display: flex; flex-wrap: wrap; gap: 2.2mm; margin: 2.5mm 0 5mm; padding: 2.5mm; background: #f7f7f9; border-radius: 3px; }}
.gal .galcap {{ width: 100%; margin: 0 0 0.5mm; font-size: 8pt; color: #555; }}
.gal figure {{ margin: 0; width: calc((100% - 4 * 2.2mm) / 5); break-inside: avoid; }}
.gal img {{ width: 100%; height: auto; display: block; border-radius: 2px; background: #fff; }}
.gal figcaption {{ font-size: 6.6pt; line-height: 1.3; color: #444; margin-top: 0.6mm; }}
.figpage {{ break-inside: avoid; margin: 4mm 0; text-align: center; }}
.figpage img {{ width: 100%; max-width: 178mm; }}
.galcap {{ font-size: 8.4pt; color: #555; }}
p.src {{ font-size: 8pt; color: #666; }}
p.ev {{ font-size: 8pt; color: #444; background: #f6f6f8; padding: 1.2mm 2mm; border-radius: 2px; }}
p.opt {{ font-size: 8.6pt; }}
"""
page = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><base href="file://{R}/설정집/"><title>에테르 크로니클 설정집 v5.2 합본</title><style>{css}</style></head><body>{body}</body></html>'
open(HTML, 'w', encoding='utf-8').write(page)
js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://{HTML}', {{ waitUntil: 'networkidle', timeout: 180000 }});
  await p.evaluate(async () => {{ await document.fonts.ready; for (const i of document.images) if (!i.complete) await new Promise(r => {{ i.onload = i.onerror = r; }}); }});
  const broken = await p.evaluate(() => [...document.images].filter(i => !i.naturalWidth).map(i => i.getAttribute('src')));
  console.log('깨진 그림', broken.length, broken.slice(0, 5));
  await p.pdf({{ path: '{PDF}', format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="width:100%;font-size:7pt;color:#888;text-align:center;font-family:sans-serif"><span class="pageNumber"></span> / <span class="totalPages"></span></div>' }});
  await b.close();
}})();
"""
open(f'{SP}/book/pdf.cjs', 'w').write(js)
r = subprocess.run(['node', f'{SP}/book/pdf.cjs'], capture_output=True, text=True, cwd=f'{SP}/book')
print(r.stdout, r.stderr[-2000:])
print('PDF', PDF, round(os.path.getsize(PDF) / 1e6, 1), 'MB')
