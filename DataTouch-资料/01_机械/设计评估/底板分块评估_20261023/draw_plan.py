from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
from matplotlib.font_manager import FontProperties
out=Path(r'D:\Develop\ESP32CODE\DataTouch\docs\底板分块评估_20261023')
font=FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc')
plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(10,10),dpi=170)
panels=[(-95,-105,190,210,'中央承力板\n190 × 210','#b9d7ec'),(-150,-105,55,210,'左边块\n55 × 210','#d9e7c3'),(95,-105,55,210,'右边块\n55 × 210','#d9e7c3'),(-150,105,150,45,'上左 150 × 45','#f5d3a0'),(0,105,150,45,'上右 150 × 45','#f5d3a0'),(-150,-150,150,45,'下左 150 × 45','#e7d2ed'),(0,-150,150,45,'下右 150 × 45','#e7d2ed')]
for x,y,w,h,label,color in panels:
 ax.add_patch(Rectangle((x,y),w,h,facecolor=color,edgecolor='white',linewidth=3))
 ty=0 if w==55 else (-52 if h==210 else (140 if y>0 else -140))
 ax.text(x+w/2,ty,label,ha='center',va='center',fontproperties=font,fontsize=11 if w>55 else 9,color='#19364d')
# Real support footprints on the existing 300 x 300 plate, in its local coordinates.
for x,y,w,h in [(-92.5,-25,185,50),(-62.45,70,100,35),(-62.45,-105,100,35)]:
 ax.add_patch(Rectangle((x,y),w,h,fill=False,edgecolor='#34536b',linewidth=1.2,linestyle='--'))
ax.text(-5,35,'滑台支架安装区',ha='center',fontproperties=font,fontsize=10,color='#34536b')
ax.text(-12.45,78,'龙门架脚',ha='center',fontproperties=font,fontsize=9,color='#34536b')
# M4 support/gantry holes and M3 slider holes, including retained prior row.
m4=[(x,y) for x in [-74.5,-19.5,35.5,70.5] for y in [-20,20]]+[(x,y) for x in [-42.45,-12.45,17.55] for y in [-92.5,92.5]]
m3=[(x,0) for x in [-50.5,-30.5,-10.5,9.5]]+[(x,y) for x in [-45.5,4.5] for y in [-10,10]]
for x,y in m4:
 ax.add_patch(Circle((x,y),4,fill=False,edgecolor='#1c405e',linewidth=1));ax.add_patch(Circle((x,y),2.25,facecolor='white',edgecolor='#1c405e',linewidth=.7))
for x,y in m3:
 ax.add_patch(Circle((x,y),3.25,fill=False,edgecolor='#1c405e',linewidth=.8));ax.add_patch(Circle((x,y),1.7,facecolor='white',edgecolor='#1c405e',linewidth=.6))
for x,y in [(110,70),(110,-70),(-85,128.5),(55,128.5)]:
 ax.add_patch(Circle((x,y),4,fill=False,edgecolor='#b55323',linewidth=1.2));ax.add_patch(Circle((x,y),2.25,facecolor='white',edgecolor='#b55323'))
# Proposed underside bridge areas, preliminary and not manufacturing holes.
for x,y,ang in [(-95,-42,0),(-95,42,0),(95,-42,0),(95,42,0),(-82,105,1),(70,105,1),(-82,-105,1),(70,-105,1)]:
 w,h=(36,24) if ang==0 else (24,36)
 ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,facecolor='#ffffff',alpha=.45,edgecolor='#7a4040',linewidth=1,linestyle=':'))
for y in [-128,128]:ax.add_patch(Rectangle((-22,y-14),44,28,facecolor='white',alpha=.45,edgecolor='#7a4040',linestyle=':'))
ax.annotate('',xy=(-150,165),xytext=(150,165),arrowprops=dict(arrowstyle='<->',color='#444'))
ax.text(0,168,'300 mm',ha='center',fontsize=11)
ax.annotate('',xy=(165,-150),xytext=(165,150),arrowprops=dict(arrowstyle='<->',color='#444'))
ax.text(170,0,'300 mm',rotation=90,va='center',fontsize=11)
ax.set_xlim(-160,183);ax.set_ylim(-160,180);ax.set_aspect('equal');ax.axis('off')
fig.suptitle('推荐：中央承力区保持整块，外围分六块',fontproperties=font,fontsize=17,y=.965)
fig.text(.5,.055,'尺寸为分区名义尺寸，板厚保持 8 mm；孔位不移动。',ha='center',fontproperties=font,fontsize=11)
fig.text(.5,.028,'虚线框：现有支架轮廓；浅色点线框：底部连接片候选区域。仅显示主要安装孔，示意图不作加工图。',ha='center',fontproperties=font,fontsize=9)
fig.savefig(out/'底板七块分区方案.png',bbox_inches='tight')
fig.savefig(out/'底板七块分区方案.svg',bbox_inches='tight')
print(out/'底板七块分区方案.png')

