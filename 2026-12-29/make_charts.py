#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os
ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(ROOT,'charts'); os.makedirs(OUT,exist_ok=True)
FONT='/System/Library/Fonts/PingFang.ttc'
def f(size,medium=False): return ImageFont.truetype(FONT,size,index=3 if medium else 2)
def t(d,xy,s,size,fill,bold=False,anchor='la'): d.text(xy,s,font=f(size,bold),fill=fill,anchor=anchor)
def rr(d,box,fill,r=8):
    x0,y0,x1,y1=box
    if x1<x0: x0,x1=x1,x0
    if x1-x0<1: return
    d.rounded_rectangle([x0,y0,x1,y1],radius=r,fill=fill)

W,H=1800,1000
img=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(img)
t(d,(80,50),'Top100 免费榜：美区 vs 中国区 类目结构',58,'#111827',True)
t(d,(80,126),'按 App Store 主类目统计（款）｜2026-12-29',30,'#6B7280')

us=[('娱乐',24),('购物',15),('摄影与录像',10),('效率',9),('财务',7),('工具',6),('社交',6),('旅行',5)]
cn=[('工具',13),('购物',12),('娱乐',10),('财务',10),('效率',9),('生活',9),('摄影与录像',8),('旅行',6)]

def panel(x0,title,data,color):
    t(d,(x0,205),title,42,'#111827',True)
    left=x0+300; right=x0+820; top=290; bottom=900
    maxv=26
    for v in range(0,maxv+1,5):
        x=left+(right-left)*v/maxv
        d.line([(x,top-10),(x,bottom)],fill='#ECEFF4',width=2)
        t(d,(x,bottom+14),str(v),22,'#9CA3AF',anchor='ma')
    rows=len(data); rh=(bottom-top)/rows
    for i,(lab,v) in enumerate(data):
        yc=top+rh*(i+0.5)
        t(d,(left-24,yc),lab,30,'#111827',anchor='rm')
        w=(right-left)*v/maxv
        rr(d,(left,yc-17,left+w,yc+17),color,8)
        t(d,(left+w+14,yc),str(v),26,color,True,anchor='lm')

panel(70,'美区',us,'#2F6BFF')
panel(950,'中国区',cn,'#F26B38')
t(d,(80,H-52),'数据：Apple Marketing Tools RSS / iTunes Lookup API，抓取于 2026-12-29。',22,'#9CA3AF')
img.save(os.path.join(OUT,'genre_structure.png'))
print('chart written')
