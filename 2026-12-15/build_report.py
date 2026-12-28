#!/usr/bin/env python3
import os, re, html, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(ROOT, '2026年12月移动应用市场调查.md')
OUT = os.path.join(ROOT, '2026年12月移动应用市场调查.html')

with open(MD, encoding='utf-8') as f:
    md = f.read().replace('\r\n', '\n')

# Split cover and body at first standalone ---
parts = re.split(r'\n---\s*\n', md, maxsplit=1)
cover_md, body_md = parts[0], parts[1] if len(parts) > 1 else ''

# Cover
m = re.search(r'^#\s+(.*)$', cover_md, re.M)
cover_title = m.group(1).strip() if m else '移动应用市场调查'
quote_lines = []
for line in cover_md.split('\n'):
    if line.strip().startswith('>'):
        t = line.strip()[1:].strip()
        if t:
            quote_lines.append(t)
cover_sub = quote_lines[0] if quote_lines else ''
cover_meta = '<br>'.join(quote_lines[1:]) if len(quote_lines) > 1 else ''

# Inline
def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    # auto-link URLs
    def link(m):
        url = m.group(1)
        trail = ''
        while url and url[-1] in '.,;:':
            trail = url[-1] + trail
            url = url[:-1]
        return f'<a href="{url}">{url}</a>{trail}'
    text = re.sub(r'(https?://[A-Za-z0-9._~:/?#\[\]@!$&\'()*+,;=%-]+)', link, text)
    text = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', text)
    return text

def slug(idx):
    return f'sec-{idx}'

toc = []
h2_count = 0
lines = body_md.split('\n')
out = []
i = 0
while i < len(lines):
    raw = lines[i].rstrip()
    s = raw.strip()
    if not s:
        i += 1
        continue
    # image
    im = re.match(r'^!\[(.*?)\]\((.*?)\)$', s)
    if im:
        alt, src = im.group(1), im.group(2)
        out.append(f'<figure><img src="{html.escape(src)}" alt="{html.escape(alt)}"><figcaption>{inline(alt)}</figcaption></figure>')
        i += 1
        continue
    # table
    if s.startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s:\-|]+\|$', lines[i+1].strip()):
        header = [c.strip() for c in s.strip('|').split('|')]
        i += 2
        rows = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
            i += 1
        classes = []
        if len(rows) <= 11:
            classes.append('keep')
        if any('上线日期' in h for h in header):
            classes.append('dates')
        cls = (' class="' + ' '.join(classes) + '"') if classes else ''
        out.append(f'<table{cls}><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in header) + '</tr></thead><tbody>')
        for r in rows:
            out.append('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>')
        out.append('</tbody></table>')
        continue
    # heading
    hm = re.match(r'^(#{1,6})\s+(.*)$', s)
    if hm:
        level = len(hm.group(1))
        text = inline(hm.group(2))
        if level == 2:
            h2_count += 1
            hid = slug(h2_count)
            toc.append((hid, hm.group(2)))
            out.append(f'<h2 id="{hid}">{text}</h2>')
        elif level == 3:
            out.append(f'<h3>{text}</h3>')
        elif level == 1:
            out.append(f'<h1>{text}</h1>')
        else:
            out.append(f'<h{level}>{text}</h{level}>')
        i += 1
        continue
    # blockquote
    if s.startswith('>'):
        buf = []
        while i < len(lines) and lines[i].strip().startswith('>'):
            t = lines[i].strip()[1:].strip()
            if t:
                buf.append(f'<p>{inline(t)}</p>')
            i += 1
        out.append('<blockquote>' + ''.join(buf) + '</blockquote>')
        continue
    # ordered list
    if re.match(r'^\d+\.\s+', s):
        items = []
        while i < len(lines):
            ls = lines[i].strip()
            if re.match(r'^\d+\.\s+', ls):
                items.append([re.sub(r'^\d+\.\s+', '', ls)])
                i += 1
            elif items and lines[i].startswith('   ') and lines[i].strip():
                items[-1].append(lines[i].strip())
                i += 1
            else:
                break
        out.append('<ol>')
        for item in items:
            out.append('<li>' + '<br>'.join(inline(x) for x in item) + '</li>')
        out.append('</ol>')
        continue
    # unordered list
    if re.match(r'^[-*+]\s+', s):
        items = []
        while i < len(lines):
            ls = lines[i].strip()
            if re.match(r'^[-*+]\s+', ls):
                items.append([re.sub(r'^[-*+]\s+', '', ls)])
                i += 1
            elif items and lines[i].startswith('   ') and lines[i].strip():
                items[-1].append(lines[i].strip())
                i += 1
            else:
                break
        out.append('<ul>')
        for item in items:
            out.append('<li>' + '<br>'.join(inline(x) for x in item) + '</li>')
        out.append('</ul>')
        continue
    # horizontal rule
    if re.fullmatch(r'-{3,}|\*{3,}|_{3,}', s):
        out.append('<hr>')
        i += 1
        continue
    # paragraph
    buf = [s]
    i += 1
    while i < len(lines):
        nxt = lines[i].strip()
        if not nxt or re.match(r'^(#{1,6}\s|>|[-*+]\s|\d+\.\s|\||!\[)', nxt) or re.fullmatch(r'-{3,}|\*{3,}|_{3,}', nxt):
            break
        buf.append(nxt)
        i += 1
    out.append('<p>' + inline(' '.join(buf)) + '</p>')

body_html = '\n'.join(out)

# TOC
toc_html = '<section class="toc-page"><div class="toc-kicker">CONTENTS</div><h1>目录</h1><ul>' + ''.join(
    f'<li><a href="#{hid}">{inline(title)}</a></li>' for hid, title in toc
) + '</ul></section>'

CSS = """
@page { size: A4; margin: 17mm 16mm 16mm 16mm; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "PingFang SC", "Songti SC", "STHeiti", "Hiragino Sans GB", sans-serif;
  font-size: 10.4pt; line-height: 1.78; color: #1f2937;
  -webkit-font-smoothing: antialiased; text-align: left;
}
.cover {
  position: relative; height: 258mm; page-break-after: always; overflow: hidden;
  padding: 16mm 6mm 0 6mm;
}
.cover:before {
  content: ""; position: absolute; left: 0; top: 0; width: 100%; height: 8mm;
  background: #1f3a5f;
}
.cover:after {
  content: "2026.12"; position: absolute; right: -5mm; bottom: 28mm;
  font-size: 150pt; font-weight: 700; color: #eef2f8; letter-spacing: -4px; z-index: 0;
}
.cover-top { position: relative; z-index: 1; font-size: 9pt; letter-spacing: 2.4px; color: #2f6bff; font-weight: 600; margin-top: 8mm; }
.cover h1 { position: relative; z-index: 1; font-size: 33pt; line-height: 1.25; margin: 16mm 0 7mm 0; letter-spacing: 0.5px; color: #111827; }
.cover-sub { position: relative; z-index: 1; font-size: 14pt; color: #374151; margin-bottom: 10mm; }
.cover-meta { position: relative; z-index: 1; font-size: 9.8pt; color: #6b7280; line-height: 1.75; border-left: 3px solid #f26b38; padding-left: 5mm; }
.cover-stats { position: relative; z-index: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-top: 22mm; width: 150mm; }
.cover-stats .stat { border-top: 1.5px solid #1f3a5f; padding-top: 3mm; }
.cover-stats .num { font-size: 24pt; font-weight: 700; color: #1f3a5f; line-height: 1.2; }
.cover-stats .lab { font-size: 9pt; color: #6b7280; line-height: 1.5; margin-top: 1.5mm; }
.cover-foot { position: absolute; left: 6mm; right: 6mm; bottom: 4mm; z-index: 1; border-top: 1px solid #e5e7eb; padding-top: 3mm; font-size: 8.5pt; color: #9ca3af; display: flex; justify-content: space-between; }
.toc-page { page-break-after: always; padding: 6mm 4mm; }
.toc-kicker { font-size: 8.5pt; letter-spacing: 2px; color: #2f6bff; font-weight: 600; }
.toc-page h1 { font-size: 26pt; margin: 2mm 0 8mm 0; color: #111827; }
.toc-page ul { columns: 2; column-gap: 12mm; padding-left: 5mm; margin: 0; list-style: none; }
.toc-page li { margin: 0 0 4.5mm 0; break-inside: avoid; font-size: 10.5pt; }
.toc-page a { color: #374151; text-decoration: none; }
.toc-page a:hover { color: #2f6bff; }
h2 {
  font-size: 16pt; color: #111827; margin: 11mm 0 4mm 0; padding: 3.5mm 0 0 0;
  border-top: 1.2px solid #e5e7eb; page-break-after: avoid; letter-spacing: 0.2px;
}
h3 { font-size: 12pt; color: #1f3a5f; margin: 7mm 0 2.5mm 0; page-break-after: avoid; }
p { margin: 0 0 3.4mm 0; text-align: justify; overflow-wrap: anywhere; }
strong { font-weight: 600; color: #111827; }
hr { border: none; border-top: 1px dashed #d1d5db; margin: 7mm 0; }
blockquote { margin: 4mm 0; padding: 3.5mm 5mm; background: #f6f8fc; border-left: 4px solid #2f6bff; color: #374151; page-break-inside: avoid; }
blockquote p { margin: 0 0 1.8mm 0; font-size: 9.8pt; }
blockquote p:last-child { margin-bottom: 0; }
ul, ol { margin: 0 0 4mm 0; padding-left: 6.5mm; }
li { margin-bottom: 2mm; overflow-wrap: anywhere; }
li > br { }
table { width: 100%; border-collapse: collapse; margin: 4.5mm 0; font-size: 8.9pt; line-height: 1.55; page-break-inside: auto; }
table.keep { page-break-inside: avoid; }
table.dates td:nth-child(5) { white-space: nowrap; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #d9dee8; padding: 2mm 2.4mm; vertical-align: top; }
th { background: #1f3a5f; color: #fff; font-weight: 600; text-align: left; white-space: nowrap; }
tbody tr:nth-child(even) { background: #f7f9fc; }
figure { margin: 5mm 0 5.5mm 0; page-break-inside: avoid; text-align: center; }
figure img { width: 100%; max-width: 170mm; border: 1px solid #e5e7eb; }
figcaption { font-size: 8.5pt; color: #6b7280; margin-top: 2mm; }
a { color: #2f6bff; text-decoration: none; }
code { font-family: "SF Mono", Menlo, monospace; font-size: 9pt; background: #f0f2f5; padding: 0.2mm 1mm; border-radius: 2px; }
"""

cover_html = f"""
<section class="cover">
  <div class="cover-top">MARKET RESEARCH · DEC 2026</div>
  <h1>{inline(cover_title)}</h1>
  <div class="cover-sub">{inline(cover_sub)}</div>
  <div class="cover-meta">{cover_meta}</div>
  <div class="cover-stats">
    <div class="stat"><div class="num">74%</div><div class="lab">2026Q3 全球 Android 操作系统份额</div></div>
    <div class="stat"><div class="num">436<span style="font-size:12pt">亿美元</span></div><div class="lab">2026Q2 全球应用内购收入，同比 +5.3%</div></div>
    <div class="stat"><div class="num">12<span style="font-size:12pt">款</span></div><div class="lab">美区 Top100 中 2026 年上线的 App</div></div>
    <div class="stat"><div class="num">4<span style="font-size:12pt">款</span></div><div class="lab">中国区 Top100 中 2026 年上线的 App</div></div>
  </div>
  <div class="cover-foot"><span>2026年12月移动应用市场调查</span><span>附表：app_market_data_2026-12-15.xlsx</span><span>数据截止 2026-12-15 · Asia/Shanghai</span></div>
</section>
"""

doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>2026年12月移动应用市场调查</title>
<style>{CSS}</style></head>
<body>
{cover_html}
{toc_html}
<main>
{body_html}
</main>
</body></html>"""

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(doc)
print('HTML written:', OUT, len(doc))
