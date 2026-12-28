#!/usr/bin/env python3
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import DataBarRule

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, 'data.json'), encoding='utf-8') as f:
    data = json.load(f)

wb = Workbook()
# remove default
wb.remove(wb.active)

NAVY = '1F3A5F'
BLUE = '2F6BFF'
ORANGE = 'F26B38'
LIGHT = 'F3F6FB'
WHITE = 'FFFFFF'
GRAY = '6B7280'

thin = Side(style='thin', color='D9DEE8')
border = Border(left=thin, right=thin, top=thin, bottom=thin)
header_font = Font(name='PingFang SC', size=11, bold=True, color=WHITE)
body_font = Font(name='PingFang SC', size=10.5, color='111827')
small_font = Font(name='PingFang SC', size=9.5, color=GRAY)

def style_sheet(ws, widths, freeze='A2', autofilter=True, zoom=90):
    ws.freeze_panes = freeze
    ws.sheet_view.zoomScale = zoom
    if autofilter and ws.max_row >= 2:
        ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
    for idx, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    # header
    for c in ws[1]:
        c.font = header_font
        c.fill = PatternFill('solid', fgColor=NAVY)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 28
    # body
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = body_font
            c.border = border
            c.alignment = Alignment(vertical='center', wrap_text=False)
    # zebra
    for r in range(2, ws.max_row + 1):
        if r % 2 == 0:
            for c in ws[r]:
                c.fill = PatternFill('solid', fgColor=LIGHT)

def add_table_sheet(name, headers, rows, widths, tab_color=NAVY, link_col=None):
    ws = wb.create_sheet(name)
    ws.sheet_properties.tabColor = tab_color
    ws.append(headers)
    for row in rows:
        ws.append(row)
    style_sheet(ws, widths)
    # hyperlinks
    if link_col:
        for r in range(2, ws.max_row + 1):
            v = ws.cell(row=r, column=link_col).value
            if v:
                ws.cell(row=r, column=link_col).hyperlink = v
                ws.cell(row=r, column=link_col).font = Font(name='PingFang SC', size=10, color='2F6BFF', underline='single')
    return ws

# README
ws = wb.create_sheet('说明')
ws.sheet_properties.tabColor = ORANGE
ws.column_dimensions['A'].width = 24
ws.column_dimensions['B'].width = 110
ws['A1'] = '2026年12月移动应用市场调查 · 数据附表'
ws['A1'].font = Font(name='PingFang SC', size=18, bold=True, color=NAVY)
ws.merge_cells('A1:B1')
ws.row_dimensions[1].height = 36
items = [
    ('数据截止', '2026-12-15（Asia/Shanghai）'),
    ('覆盖榜单', 'App Store 美区/中国区 Top100 免费榜、Top100 畅销榜；小米应用商店 Top100 应用榜'),
    ('新App口径', '在上述 Top100 中，按上线日期筛选 2026 年新上线（主表）及 2025 年上线（对照）的应用'),
    ('App Store 数据', 'Apple Marketing Tools RSS（Top Free）、iTunes RSS（Top Grossing）、iTunes Lookup API（上线日期、类目、评分数）'),
    ('小米应用商店数据', 'https://app.mi.com/topList，抓取于 2026-12-15，页面实时排名'),
    ('Google Play 数据', 'AndroidRank 累计评分数榜（非实时下载榜）；Google Play Best of Play 2026、Sensor Tower 市场报告'),
    ('重要限制', 'Google Play 官方实时 Top100 无公开 API，未纳入本表；小米榜仅代表一家国内安卓渠道；榜单为时点数据，排名会快速变化'),
    ('工作表', 'iOS_US_Top100_Free / iOS_CN_Top100_Free / iOS_US_Top100_Grossing / iOS_CN_Top100_Grossing / Top100_NewApps / Xiaomi_Top100 / Android_GooglePlay_TopRated / Top10_Charts'),
    ('主要来源', 'Apple RSS；Sensor Tower 2026Q2 报告；QuestMobile；Counterpoint；Google Play Best of Play 2026；AppGallery Awards 2026；AndroidRank'),
]
r = 3
for k, v in items:
    ws.cell(row=r, column=1, value=k).font = Font(name='PingFang SC', size=10.5, bold=True, color='111827')
    ws.cell(row=r, column=2, value=v).font = Font(name='PingFang SC', size=10.5, color='111827')
    ws.cell(row=r, column=2).alignment = Alignment(wrap_text=True, vertical='top')
    ws.row_dimensions[r].height = 30 if len(v) < 60 else 44
    r += 1
ws.sheet_view.showGridLines = False

# iOS free sheets
for country, tab in [('us', 'iOS_US_Top100_Free'), ('cn', 'iOS_CN_Top100_Free')]:
    rows = []
    for x in data['ios'][country]['free']['rows']:
        rows.append([x['rank'], x['name'], x['developer'], x['genre'], x['release_date'], x['rating_count'], x['avg_rating'], x['url']])
    ws = add_table_sheet(tab, ['排名', 'App', '开发者', '主类目', '上线日期', '评分数', '平均评分', 'App Store 链接'], rows,
                         [8, 42, 32, 16, 13, 12, 10, 55], tab_color=BLUE, link_col=8)
    if country == 'us':
        ws.conditional_formatting.add(f'F2:F101', DataBarRule(start_type='min', end_type='max', color='5B8FF9', showValue=True))
    else:
        ws.conditional_formatting.add(f'F2:F101', DataBarRule(start_type='min', end_type='max', color='F6BD16', showValue=True))

# iOS grossing sheets
for country, tab in [('us', 'iOS_US_Top100_Grossing'), ('cn', 'iOS_CN_Top100_Grossing')]:
    rows = []
    for x in data['ios'][country]['grossing']['rows']:
        rows.append([x['rank'], x['name'], x['developer'], x['genre'], x['url']])
    add_table_sheet(tab, ['排名', 'App', '开发者', '类目', 'App Store 链接'], rows,
                    [8, 42, 34, 16, 55], tab_color='6C8EBF', link_col=5)

# New apps 2025-2026
rows = []
for country, label in [('us', '美区'), ('cn', '中国区')]:
    for x in data['summary'][country]['new_2025_2026']:
        rows.append([label, x['release_date'][:4], x['rank'], x['name'], x['developer'], x['genre'], x['release_date'], x['rating_count'], x['avg_rating']])
rows.sort(key=lambda r: (r[0], r[1], r[2]))
ws = add_table_sheet('Top100_NewApps', ['地区', '上线年份', 'Top100排名', 'App', '开发者', '主类目', '上线日期', '评分数', '平均评分'],
                     rows, [10, 10, 11, 42, 34, 16, 13, 12, 10], tab_color=ORANGE)
ws.conditional_formatting.add(f'H2:H{ws.max_row}', DataBarRule(start_type='min', end_type='max', color='F6BD16', showValue=True))

# Xiaomi
rows = [[x['rank'], x['name'], x['genre'], x['package'], f"https://app.mi.com/details?id={x['package']}"] for x in data['xiaomi']]
ws = add_table_sheet('Xiaomi_Top100', ['排名', 'App', '类目', '包名', '小米商店链接'], rows,
                     [8, 40, 16, 36, 52], tab_color='27AE60', link_col=5)
ws.conditional_formatting.add(f'C2:C{ws.max_row}', DataBarRule(start_type='min', end_type='max', color='27AE60', showValue=True))

# AndroidRank top rated
ar = [
    (1, 'WhatsApp', 'Communication', 249049943, 10000, 4.63),
    (2, 'Facebook', 'Social', 188412454, 10000, 4.56),
    (3, 'YouTube', 'Video Players', 172642179, 10000, 3.81),
    (4, 'Instagram', 'Social', 169902962, 5000, 3.98),
    (5, 'Free Fire', 'Game Action', 130581471, 1000, 4.36),
    (6, 'Messenger', 'Communication', 115239336, 5000, 4.71),
    (7, 'Flipkart', 'Shopping', 78637780, 1000, 4.46),
    (8, 'TikTok', 'Social', 70665954, 1000, 3.94),
    (9, 'ChatGPT', 'Productivity', 70534765, 1000, 4.79),
    (10, 'Clash of Clans', 'Game Strategy', 61130173, 500, 4.51),
    (11, 'Roblox', 'Game Adventure', 54388729, 1000, 4.26),
    (12, 'Google Photos', 'Photography', 54313035, 10000, 4.39),
    (13, 'Google Gemini', 'Productivity', 53485648, 1000, 4.57),
    (14, 'Phone by Google', 'Tools', 53328006, 5000, 4.44),
    (15, 'Duolingo', 'Education', 52398673, 1000, 4.75),
    (16, 'Google Messages', 'Communication', 52347184, 10000, 4.58),
    (17, 'Google Chrome', 'Communication', 49642046, 10000, 4.12),
    (18, 'PUBG Mobile', 'Game Action', 48878710, 1000, 4.33),
    (19, 'Google Play services', 'Tools', 44427508, 10000, 4.32),
    (20, 'Clash Royale', 'Game Strategy', 41889582, 500, 4.41),
]
rows = [[r[0], r[1], r[2], r[3], r[4]/1000, r[5]] for r in ar]
ws = add_table_sheet('Android_GooglePlay_TopRated', ['排名', 'App', '类目', '累计评分数', '安装量（十亿）', '平均评分'], rows,
                     [8, 28, 18, 16, 14, 10], tab_color='8E44AD')
ws.conditional_formatting.add(f'D2:D{ws.max_row}', DataBarRule(start_type='min', end_type='max', color='8E44AD', showValue=True))
# note row
nr = ws.max_row + 2
ws.cell(row=nr, column=1, value='注：AndroidRank 按 Google Play 累计评分数排序，不是实时下载榜；安装量为 Google Play 公布区间的中位估计。').font = small_font
ws.merge_cells(start_row=nr, start_column=1, end_row=nr, end_column=6)

# Top10 summary
rows = []
for country, label in [('us', '美区'), ('cn', '中国区')]:
    for x in data['ios'][country]['free']['rows'][:10]:
        rows.append([label, '免费榜', x['rank'], x['name'], x['developer'], x['genre']])
    for x in data['ios'][country]['grossing']['rows'][:10]:
        rows.append([label, '畅销榜', x['rank'], x['name'], x['developer'], x['genre']])
add_table_sheet('Top10_Charts', ['地区', '榜单', '排名', 'App', '开发者', '类目'], rows,
                [10, 10, 8, 42, 34, 16], tab_color='E67E22')

wb.save(os.path.join(ROOT, 'app_market_data_2026-12-15.xlsx'))
print('xlsx written')
