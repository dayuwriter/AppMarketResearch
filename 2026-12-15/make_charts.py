#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'charts')
os.makedirs(OUT, exist_ok=True)

FONT_REG = '/System/Library/Fonts/PingFang.ttc'
FONT_MED = '/System/Library/Fonts/PingFang.ttc'

def font(size, medium=False):
    return ImageFont.truetype(FONT_MED if medium else FONT_REG, size, index=3 if medium else 2)

def text(draw, xy, s, size, fill, bold=False, anchor='la'):
    draw.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor)

def rounded_bar(draw, box, fill, radius=None):
    x0, y0, x1, y1 = box
    if x1 < x0:
        x0, x1 = x1, x0
    if x1 - x0 < 1:
        return
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius or min(10, (y1-y0)//2), fill=fill)

def dashed_hline(draw, x0, x1, y, fill, dash=8, gap=8):
    x = x0
    while x < x1:
        draw.line([(x, y), (min(x+dash, x1), y)], fill=fill, width=2)
        x += dash + gap

# ---------- Chart 1: category mix ----------
W, H = 2000, 1180
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
text(d, (80, 52), 'App Store Top100 免费应用类目结构', 58, '#111827', True)
text(d, (80, 128), '美区 vs 中国区｜2026-12-15｜按 iTunes Lookup 主类目统计', 30, '#6B7280')

labels = ['购物', '娱乐', '效率', '财务', '社交', '摄影与录像', '工具', '生活', '旅行', '其他']
us = [20, 16, 13, 8, 8, 7, 5, 5, 4, 14]
cn = [11, 8, 11, 10, 5, 8, 12, 9, 6, 20]
colors = {'us': '#2F6BFF', 'cn': '#F26B38'}
# legend
lx = 1450
rounded_bar(d, (lx, 78, lx+34, 102), colors['us'], 8)
text(d, (lx+48, 70), '美区', 28, '#111827')
rounded_bar(d, (lx+150, 78, lx+184, 102), colors['cn'], 8)
text(d, (lx+198, 70), '中国区', 28, '#111827')

left, right, top, bottom = 380, 1860, 210, 1040
maxv = 24
rows = len(labels)
row_h = (bottom - top) / rows
# grid + ticks
for v in range(0, maxv+1, 4):
    x = left + (right-left) * v / maxv
    d.line([(x, top-18), (x, bottom)], fill='#E5E7EB', width=2)
    text(d, (x, bottom+12), str(v), 24, '#9CA3AF', anchor='ma')
for i, lab in enumerate(labels):
    yc = top + row_h * (i + 0.5)
    text(d, (left-28, yc), lab, 30, '#111827', anchor='rm')
    bar_h = 30
    # US bar above center, CN below
    usw = (right-left) * us[i] / maxv
    cnw = (right-left) * cn[i] / maxv
    rounded_bar(d, (left, yc - bar_h - 5, left + usw, yc - 5), colors['us'], 7)
    rounded_bar(d, (left, yc + 5, left + cnw, yc + 5 + bar_h), colors['cn'], 7)
    text(d, (left + usw + 12, yc - 33), str(us[i]), 24, colors['us'], True)
    text(d, (left + cnw + 12, yc + 25), str(cn[i]), 24, colors['cn'], True)

d.line([(left, bottom), (right, bottom)], fill='#9CA3AF', width=2)
text(d, (80, H-52), '数据：Apple Marketing Tools RSS / iTunes Lookup API，抓取于 2026-12-15。', 24, '#9CA3AF')
img.save(os.path.join(OUT, 'top100_categories.png'))

# ---------- Chart 2: launch-year cohorts ----------
W, H = 1800, 760
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
text(d, (80, 50), 'Top100 免费榜应用上线年份分布', 56, '#111827', True)
text(d, (80, 122), '美区新应用占比更高，中国区仍由十年前上线的产品主导', 30, '#6B7280')

segments = [
    ('2015年及以前', '#A7B4C9'),
    ('2016–2020', '#6C8EBF'),
    ('2021–2024', '#2A9D8F'),
    ('2025–2026', '#F26B38'),
]
data = {'美区': [44, 19, 17, 20], '中国区': [62, 23, 7, 8]}
left, right = 270, 1680
top = 245
bar_h = 88
gap = 55
# axis
for v in range(0, 101, 20):
    x = left + (right-left) * v / 100
    d.line([(x, top-30), (x, top + 2*(bar_h+gap)+10)], fill='#E5E7EB', width=2)
    text(d, (x, top + 2*(bar_h+gap)+30), f'{v}%', 24, '#9CA3AF', anchor='ma')
for i, (country, vals) in enumerate(data.items()):
    y0 = top + i*(bar_h+gap)
    text(d, (left-30, y0+bar_h/2), country, 32, '#111827', True, anchor='rm')
    x = left
    for j, v in enumerate(vals):
        w = (right-left) * v / 100
        d.rectangle([x, y0, x+w, y0+bar_h], fill=segments[j][1])
        if w > 70:
            text(d, (x+w/2, y0+bar_h/2-2), str(v), 28, 'white', True, anchor='mm')
        x += w
# legend
lx = 80
ly = H-78
for lab, color in segments:
    d.rounded_rectangle([lx, ly, lx+26, ly+26], radius=5, fill=color)
    text(d, (lx+36, ly-4), lab, 24, '#374151')
    lx += 250
text(d, (1300, H-78), '单位：款（Top100 内）', 24, '#9CA3AF')
text(d, (80, H-26), '数据：Apple Marketing Tools RSS / iTunes Lookup API，抓取于 2026-12-15。', 22, '#9CA3AF')
img.save(os.path.join(OUT, 'launch_year_cohorts.png'))

# ---------- Chart 3: Q2 growth ----------
W, H = 1800, 1000
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
text(d, (80, 50), '2026Q2 全球移动应用市场同比增速', 56, '#111827', True)
text(d, (80, 122), '下载量趋稳，收入向非游戏和生成式 AI 迁移', 30, '#6B7280')

items = [
    ('生成式 AI 内购收入', 108.0),
    ('非游戏内购收入', 14.6),
    ('Google Play 收入', 9.7),
    ('总内购收入', 5.3),
    ('iOS 收入', 3.2),
    ('总下载量', -0.3),
    ('游戏内购收入', -4.5),
    ('游戏下载量', -12.0),
]
left, right = 500, 1670
top, bottom = 230, 860
xmin, xmax = -25, 120

def xmap(v):
    return left + (right-left) * (v - xmin) / (xmax - xmin)

# grid
for v in range(-20, 121, 20):
    x = xmap(v)
    d.line([(x, top-20), (x, bottom)], fill='#E5E7EB', width=2)
    text(d, (x, bottom+14), f'{v}%', 22, '#9CA3AF', anchor='ma')
# zero line
xz = xmap(0)
d.line([(xz, top-30), (xz, bottom+4)], fill='#6B7280', width=3)
rows = len(items)
row_h = (bottom - top) / rows
for i, (lab, v) in enumerate(items):
    yc = top + row_h * (i+0.5)
    text(d, (left-30, yc), lab, 29, '#111827', anchor='rm')
    bh = 34
    xv = xmap(v)
    if v >= 0:
        rounded_bar(d, (xz, yc-bh/2, xv, yc+bh/2), '#2F6BFF', 8)
        text(d, (xv+12, yc), f'+{v:g}%', 25, '#2F6BFF', True, anchor='lm')
    else:
        rounded_bar(d, (xv, yc-bh/2, xz, yc+bh/2), '#D64545', 8)
        text(d, (xv-12, yc), f'{v:g}%', 25, '#D64545', True, anchor='rm')
text(d, (80, H-52), '数据：Sensor Tower《2026年第二季度移动应用指数报告》（2026-12-15）；同比口径。', 22, '#9CA3AF')
img.save(os.path.join(OUT, 'q2_growth.png'))
print('charts written')
