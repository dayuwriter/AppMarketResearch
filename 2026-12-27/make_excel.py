#!/usr/bin/env python3
import json, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import DataBarRule

ROOT=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT,'data.json'),encoding='utf-8') as f: data=json.load(f)
with open('/Users/a1-6/Desktop/应用市场调查/2026-12-18/data.json',encoding='utf-8') as f: base=json.load(f)

NAVY='1F3A5F'; BLUE='2F6BFF'; ORANGE='F26B38'; LIGHT='F3F6FB'; WHITE='FFFFFF'; GRAY='6B7280'
thin=Side(style='thin',color='D9DEE8'); border=Border(left=thin,right=thin,top=thin,bottom=thin)
header_font=Font(name='PingFang SC',size=11,bold=True,color=WHITE)
body_font=Font(name='PingFang SC',size=10.5,color='111827')
small_font=Font(name='PingFang SC',size=9.5,color=GRAY)

def style_sheet(ws,widths,freeze='A2',autofilter=True,zoom=90):
    ws.freeze_panes=freeze; ws.sheet_view.zoomScale=zoom
    if autofilter and ws.max_row>=2:
        ws.auto_filter.ref=f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    for c in ws[1]:
        c.font=header_font; c.fill=PatternFill('solid',fgColor=NAVY)
        c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True); c.border=border
    ws.row_dimensions[1].height=30
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font=body_font; c.border=border; c.alignment=Alignment(vertical='center',wrap_text=False)
    for r in range(2,ws.max_row+1):
        if r%2==0:
            for c in ws[r]: c.fill=PatternFill('solid',fgColor=LIGHT)

def add_sheet(name,headers,rows,widths,tab=NAVY,link_col=None):
    ws=wb.create_sheet(name); ws.sheet_properties.tabColor=tab; ws.append(headers)
    for row in rows: ws.append(row)
    style_sheet(ws,widths)
    if link_col:
        for r in range(2,ws.max_row+1):
            v=ws.cell(row=r,column=link_col).value
            if v:
                ws.cell(row=r,column=link_col).hyperlink=v
                ws.cell(row=r,column=link_col).font=Font(name='PingFang SC',size=10,color='2F6BFF',underline='single')
    return ws

wb=Workbook(); wb.remove(wb.active)

# README
ws=wb.create_sheet('说明'); ws.sheet_properties.tabColor=ORANGE
ws.column_dimensions['A'].width=22; ws.column_dimensions['B'].width=115
ws['A1']='2026年12月27日应用市场调查 · 数据附表'; ws['A1'].font=Font(name='PingFang SC',size=18,bold=True,color=NAVY)
ws.merge_cells('A1:B1'); ws.row_dimensions[1].height=36
items=[
 ('数据截止','2026-12-27（Asia/Shanghai），基线为 2026-12-18；补跑 2026-12-26 定时任务'),
 ('覆盖榜单','App Store 美区/中国区 Top100 免费应用榜、Top100 畅销榜；小米应用商店 Top100 应用榜'),
 ('Top100口径','App Store 免费应用榜（不含游戏）；支付宝、淘宝、腾讯视频、个人税费等标题变化按同一 App 处理'),
 ('变化口径','Daily_Changes 列示 Top100 新进入/退出、Top10 进入/退出、同一 App 的标题变化；Rank_Movers 列示主要排名升降'),
 ('数据来源','Apple Marketing Tools RSS、iTunes RSS、iTunes Lookup；小米应用商店；AndroidRank；Google Play 年度榜（上期）'),
 ('工作表','Cohort_Summary / Daily_Changes / Rank_Movers / iOS_US_Top100_Free / iOS_CN_Top100_Free / iOS_US_Top100_Grossing / iOS_CN_Top100_Grossing / Top100_NewApps / US_Device_Companions / Xiaomi_Top100 / Android_GooglePlay_TopRated / Top10_Charts'),
 ('限制','Google Play 无可公开抓取的实时 Top100；小米榜仅代表一家国内安卓渠道；榜单为时点数据，会受买量、活动和算法影响'),
 ('基线报告','../2026-12-18/2026年12月18日应用市场调查.pdf'),
]
r=3
for k,v in items:
    ws.cell(row=r,column=1,value=k).font=Font(name='PingFang SC',size=10.5,bold=True,color='111827')
    ws.cell(row=r,column=2,value=v).font=Font(name='PingFang SC',size=10.5,color='111827')
    ws.cell(row=r,column=2).alignment=Alignment(wrap_text=True,vertical='top')
    ws.row_dimensions[r].height=30 if len(v)<80 else 46
    r+=1
ws.sheet_view.showGridLines=False

# Cohort summary
rows=[
 ['美区','2026年上线 Top100',14,7,-7],
 ['中国区','2026年上线 Top100',8,5,-3],
 ['美区','2025—2026年上线 Top100',21,13,-8],
 ['中国区','2025—2026年上线 Top100',12,10,-2],
 ['美区','本期新进入 Top100',None,37,None],
 ['中国区','本期新进入 Top100（剔除改名）',None,12,None],
 ['美区','设备配套类 App',None,27,None],
]
add_sheet('Cohort_Summary',['地区','指标','2026-12-18','2026-12-27','变化'],rows,[10,38,14,14,10],tab=BLUE)

# Exact changes helper
title_changes={
 ('cn','free'): [
   ('支付宝-你的AI生活伙伴','支付宝-你的生活伙伴'),
   ('个人所得税','个人税费'),
   ('淘宝-双旦礼遇季！','淘宝-年货节！'),
   ('腾讯视频-《雪中悍刀行》独播','腾讯视频-《喜人奇妙夜3》独播'),
 ],
 ('cn','grossing'): [
   ('腾讯视频-《雪中悍刀行》独播','腾讯视频-《喜人奇妙夜3》独播'),
   ('支付宝-你的AI生活伙伴','支付宝-你的生活伙伴'),
   ('最佳球会-重塑经典版本','最佳球会-米兰王朝版本'),
 ],
}
def find_row(rows,name):
    for r in rows:
        if r['name']==name: return r
    return None

change_rows=[]
for c,label in [('us','美区'),('cn','中国区')]:
    for kind,kind_label in [('free','免费榜'),('grossing','畅销榜')]:
        old=base['ios'][c][kind]['rows']; new=data['ios'][c][kind]['rows']
        old_names={r['name'] for r in old}; new_names={r['name'] for r in new}
        # top10 changes first
        for r in new[:10]:
            if r['name'] not in {x['name'] for x in old[:10]}:
                change_rows.append([label,kind_label,'进入Top10',r['name'],r.get('developer',''),r.get('genre',''),r.get('release_date',''),None,r['rank'],''])
        for r in old[:10]:
            if r['name'] not in {x['name'] for x in new[:10]}:
                change_rows.append([label,kind_label,'退出Top10',r['name'],r.get('developer',''),r.get('genre',''),r.get('release_date',''),r['rank'],None,''])
        # entrants/exits
        for r in new:
            if r['name'] not in old_names:
                change_rows.append([label,kind_label,'新进入Top100',r['name'],r.get('developer',''),r.get('genre',''),r.get('release_date',''),None,r['rank'],''])
        for r in old:
            if r['name'] not in new_names:
                change_rows.append([label,kind_label,'退出Top100',r['name'],r.get('developer',''),r.get('genre',''),r.get('release_date',''),r['rank'],None,''])
        # title changes
        for oldname,newname in title_changes.get((c,kind),[]):
            oldr=find_row(old,oldname); newr=find_row(new,newname)
            if oldr and newr:
                change_rows.append([label,kind_label,'标题变化（同一App）',f'{oldname} → {newname}',newr.get('developer',''),newr.get('genre',''),newr.get('release_date',''),oldr['rank'],newr['rank'],'不计入新增App'])
ws.add_sheet if False else None
add_sheet('Daily_Changes',['地区','榜单','类型','App','开发者','类目','上线日期','旧排名','新排名','备注'],change_rows,
          [8,9,18,55,30,15,13,9,9,20],tab=ORANGE)

# Rank movers
rowsm=[]
for c,label in [('us','美区'),('cn','中国区')]:
    for kind,kind_label in [('free','免费榜'),('grossing','畅销榜')]:
        old=base['ios'][c][kind]['rows']; new=data['ios'][c][kind]['rows']
        om={r['name']:r['rank'] for r in old}
        changes=[]
        for r in new:
            if r['name'] in om and r['rank']!=om[r['name']]:
                changes.append((r['rank']-om[r['name']],r,om[r['name']]))
        # exclude title-change apps from mover sheet? exact name not common anyway
        for d,r,oldrank in sorted(changes, key=lambda x: x[0])[:8]:
            rowsm.append([label,kind_label,'上升',r['name'],r.get('developer',''),r.get('genre',''),r.get('release_date',''),oldrank,r['rank'],r['rank']-oldrank])
        for d,r,oldrank in sorted(changes, key=lambda x: x[0], reverse=True)[:8]:
            rowsm.append([label,kind_label,'下降',r['name'],r.get('developer',''),r.get('genre',''),r.get('release_date',''),oldrank,r['rank'],r['rank']-oldrank])
add_sheet('Rank_Movers',['地区','榜单','方向','App','开发者','类目','上线日期','旧排名','新排名','变化（新-旧）'],rowsm,
          [8,9,8,42,30,15,13,9,9,8],tab='6C8EBF')

# iOS free
for c,tab in [('us','iOS_US_Top100_Free'),('cn','iOS_CN_Top100_Free')]:
    rows=[]
    for r in data['ios'][c]['free']['rows']:
        rows.append([r['rank'],r['name'],r['developer'],r['genre'],r['release_date'],r['rating_count'],r['avg_rating'],r['url']])
    ws=add_sheet(tab,['排名','App','开发者','主类目','上线日期','评分数','平均评分','App Store 链接'],rows,[8,44,34,16,12,12,10,55],tab=BLUE,link_col=8)
    ws.conditional_formatting.add('F2:F101',DataBarRule(start_type='min',end_type='max',color='5B8FF9',showValue=True))

# iOS grossing
for c,tab in [('us','iOS_US_Top100_Grossing'),('cn','iOS_CN_Top100_Grossing')]:
    rows=[]
    for r in data['ios'][c]['grossing']['rows']:
        rows.append([r['rank'],r['name'],r['developer'],r['genre'],r.get('url','')])
    add_sheet(tab,['排名','App','开发者','类目','App Store 链接'],rows,[8,44,36,16,55],tab='6C8EBF',link_col=5)

# Top100 new apps
rows=[]
for c,label in [('us','美区'),('cn','中国区')]:
    for r in data['summary'][c]['new_2025_2026']:
        rows.append([label,r['release_date'][:4],r['rank'],r['name'],r['developer'],r['genre'],r['release_date'],r['rating_count'],r['avg_rating']])
rows.sort(key=lambda r:(r[0],r[1],r[2]))
ws=add_sheet('Top100_NewApps',['地区','上线年份','Top100排名','App','开发者','主类目','上线日期','评分数','平均评分'],rows,
             [10,10,11,44,34,16,13,12,10],tab=ORANGE)
ws.conditional_formatting.add(f'H2:H{ws.max_row}',DataBarRule(start_type='min',end_type='max',color='F6BD16',showValue=True))

# Xiaomi
xiaomi_rows=[[r['rank'],r['name'],r['genre'],r['package'],f"https://app.mi.com/details?id={r['package']}"] for r in data['xiaomi']]
# US device companion apps
device_rows=[[r['rank'],r['name'],r['developer'],r['genre'],r['release_date']] for r in data.get('us_device_companions',[])]
add_sheet('US_Device_Companions',['排名','App','开发者','主类目','上线日期'],device_rows,[8,44,34,16,12],tab='F26B38')

add_sheet('Xiaomi_Top100',['排名','App','类目','包名','小米商店链接'],xiaomi_rows,[8,42,16,38,52],tab='27AE60',link_col=5)

# AndroidRank
ar=[
 (1,'WhatsApp','Communication',249049943,10000,4.63),(2,'Facebook','Social',188412454,10000,4.56),(3,'YouTube','Video Players',172642179,10000,3.81),(4,'Instagram','Social',169902962,5000,3.98),(5,'Free Fire: Storm Arena','Game Action',130581471,1000,4.36),(6,'Messenger','Communication',115239336,5000,4.71),(7,'Flipkart','Shopping',78637780,1000,4.46),(8,'TikTok','Social',70665954,1000,3.94),(9,'ChatGPT','Productivity',70534765,1000,4.79),(10,'Clash of Clans','Game Strategy',61130173,500,4.51),(11,'Roblox','Game Adventure',54388729,1000,4.26),(12,'Google Photos','Photography',54313035,10000,4.39),(13,'Google Gemini','Productivity',53485648,1000,4.57),(14,'Phone by Google','Tools',53328006,5000,4.44),(15,'Duolingo','Education',52398673,1000,4.75),(16,'Google Messages','Communication',52347184,10000,4.58),(17,'Google Chrome','Communication',49642046,10000,4.12),(18,'PUBG Mobile','Game Action',48878710,1000,4.33),(19,'Google Play services','Tools',44427508,10000,4.32),(20,'Clash Royale','Game Strategy',41889582,500,4.41),]
rows=[[r[0],r[1],r[2],r[3],r[4]/1000,r[5]] for r in ar]
ws=add_sheet('Android_GooglePlay_TopRated',['排名','App','类目','累计评分数','安装量（十亿）','平均评分'],rows,[8,30,18,16,14,10],tab='8E44AD')
ws.conditional_formatting.add('D2:D21',DataBarRule(start_type='min',end_type='max',color='8E44AD',showValue=True))
nr=ws.max_row+2
ws.cell(row=nr,column=1,value='注：AndroidRank 按 Google Play 累计评分数排序，不是实时下载榜；本期 Top20 与 12 月 15 日一致。').font=small_font
ws.merge_cells(start_row=nr,start_column=1,end_row=nr,end_column=6)

# Top10 charts
rows=[]
for c,label in [('us','美区'),('cn','中国区')]:
    for r in data['ios'][c]['free']['rows'][:10]:
        rows.append([label,'免费榜',r['rank'],r['name'],r['developer'],r['genre']])
    for r in data['ios'][c]['grossing']['rows'][:10]:
        rows.append([label,'畅销榜',r['rank'],r['name'],r['developer'],r['genre']])
add_sheet('Top10_Charts',['地区','榜单','排名','App','开发者','类目'],rows,[10,10,8,44,34,16],tab='E67E22')

wb.save(os.path.join(ROOT,'app_market_data_2026-12-27.xlsx'))
print('xlsx written')
