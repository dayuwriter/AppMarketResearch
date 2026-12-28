#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os

ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(ROOT,'charts'); os.makedirs(OUT,exist_ok=True)
FONT='/System/Library/Fonts/PingFang.ttc'
def f(size,medium=False): return ImageFont.truetype(FONT,size,index=3 if medium else 2)
def t(d,xy,s,size,fill,bold=False,anchor='la'): d.text(xy,s,font=f(size,bold),fill=fill,anchor=anchor)
def rr(d,box,fill,r=10):
    x0,y0,x1,y1=box
    if x1<x0: x0,x1=x1,x0
    if x1-x0<1: return
    d.rounded_rectangle([x0,y0,x1,y1],radius=r,fill=fill)

W,H=1600,850
img=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(img)
t(d,(80,50),'Top100 中 2026 年上线 App 数量',58,'#111827',True)
t(d,(80,126),'对比 2026-12-18 与 2026-12-27｜按 App Store 首次上线日期统计',30,'#6B7280')
# legend
rr(d,(1080,80,1114,104),'#A7B4C9',8); t(d,(1128,72),'12-18',28,'#111827')
rr(d,(1250,80,1284,104),'#2F6BFF',8); t(d,(1298,72),'12-27',28,'#111827')

# plot
left,right,top,bottom=180,1480,230,700
maxv=16
# grid
for v in range(0,maxv+1,4):
    y=bottom-(bottom-top)*v/maxv
    d.line([(left,y),(right,y)],fill='#E5E7EB',width=2)
    t(d,(left-20,y),str(v),24,'#9CA3AF',anchor='rm')
# groups
groups=[('美区',(14,7),-7),('中国区',(8,5),-3)]
x_centers=[480,1080]
bar_w=120; gap=40
for (label,(v1,v2),inc),xc in zip(groups,x_centers):
    # baseline
    x1=xc-bar_w-12; x2=xc+12
    h1=(bottom-top)*v1/maxv; h2=(bottom-top)*v2/maxv
    rr(d,(x1,bottom-h1,x1+bar_w,bottom),'#A7B4C9',8)
    rr(d,(x2,bottom-h2,x2+bar_w,bottom),'#2F6BFF',8)
    t(d,(x1+bar_w/2,bottom-h1-34),str(v1),30,'#6B7280',True,anchor='ma')
    t(d,(x2+bar_w/2,bottom-h2-34),str(v2),30,'#2F6BFF',True,anchor='ma')
    t(d,(xc,bottom+28),label,34,'#111827',True,anchor='ma')
    t(d,(xc,bottom+76),f'{inc:+d}',28,'#D64545',True,anchor='ma')
# baseline x labels
t(d,(left-20,bottom),'0',24,'#9CA3AF',anchor='rm')
t(d,(80,H-48),'数据：Apple Marketing Tools RSS / iTunes Lookup API，抓取于 2026-12-27。',22,'#9CA3AF')
img.save(os.path.join(OUT,'cohort_compare.png'))
print('chart written')
