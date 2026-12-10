"""Dimensioned layout illustration; clip outlines are reference envelopes, not supplier CAD."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).parent
im = Image.new('RGB', (1400, 1450), 'white')
d = ImageDraw.Draw(im)
font_path = 'C:/Windows/Fonts/msyh.ttc'
def font(n): return ImageFont.truetype(font_path, n)
def xy(x, y): return (700 + x*9, 705 - y*9)
def rect(a,b,c,e,fill,outline='#334155',width=2):
    d.rectangle([xy(a,e),xy(c,b)],fill=fill,outline=outline,width=width)
def label(pos,text,size=25,fill='#334155',anchor=None):
    d.text(pos,text,font=font(size),fill=fill,anchor=anchor)

label((700,48),'六轴力传感器支架 · 四角夹片布置',36,anchor='mt')
label((700,110),'单位：mm ｜ 顶面高度 27 = 底板 6 + 传感器 21',25,anchor='mt')
rect(-50,-50,50,50,'#dceaf3',width=4)
rect(-19,-19,19,19,'#f3f4f6')
rect(19,-8,50,8,'#f3f4f6',width=2)
# The two features meet at this line, but share the same top surface.
for a,b in [((-22,-22),(22,-22)),((-22,22),(22,22)),((-22,-22),(-22,22)),((22,8),(22,22)),((22,-22),(22,-8))]:
    pa,pb=xy(*a),xy(*b)
    for i in range(0,100,8):
        t=i/100;u=min((i+4)/100,1)
        d.line((pa[0]+(pb[0]-pa[0])*t,pa[1]+(pb[1]-pa[1])*t,pa[0]+(pb[0]-pa[0])*u,pa[1]+(pb[1]-pa[1])*u),fill='#199860',width=3)
d.ellipse([xy(-18,18),xy(18,-18)],fill='#f9e9cf',outline='#b98228',width=3)
label(xy(0,3),'传感器 Ø36',26,anchor='mm')
label(xy(0,-2),'中央空间 38 × 38',20,anchor='mm')
label(xy(35,0),'水管槽 16',21,anchor='mm')
checks=[]
for sx in [-1,1]:
    for sy in [-1,1]:
        xlo,xhi = (-46,-9.5) if sx<0 else (9.5,46)
        ylo,yhi = sy*36-4,sy*36+4
        d.rounded_rectangle([xy(xlo,yhi),xy(xhi,ylo)],radius=26,fill='#678b9f',outline='#263c4b',width=3)
        x,y=sx*38,sy*36
        d.ellipse([xy(x-2.7,y+2.7),xy(x+2.7,y-2.7)],fill='white',outline='#263c4b',width=2)
        d.line((xy(x-1.4,y),xy(x+1.4,y)),fill='#263c4b',width=3)
        assert -50<xlo<xhi<50 and -50<ylo<yhi<50
        assert yhi < -22 or ylo > 22
        checks.append(dict(hole_center=[x,y],clip_bbox=[xlo,ylo,xhi,yhi],entirely_on_outer_platform=True))
# Main outside dimension.
d.line((xy(-50,56),xy(50,56)),fill='#334155',width=2)
for x in [-50,50]: d.line((xy(x,51),xy(x,59)),fill='#334155',width=2)
label(xy(0,58),'100',26,anchor='mb')
label((700,1190),'四孔中心距：76 × 72；M3 底孔 Ø2.5，盲孔深 8',25,anchor='mt')
label((700,1240),'绿色虚线：44 × 44 内圈边界，与外平台顶面齐平',24,fill='#16824f',anchor='mt')
label((700,1300),'夹片示意：总长 36.5；宽 8、螺钉距尾端 8 为估算值',24,anchor='mt')
label((700,1340),'此图表示夹紧位置；最终以实物夹片宽度、孔位及开启行程复核。',23,anchor='mt')
im.save(out/'夹片布置与尺寸.png')
(out/'clip_envelope_check.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
