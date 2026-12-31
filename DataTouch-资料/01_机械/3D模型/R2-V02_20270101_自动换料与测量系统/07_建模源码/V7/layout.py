from pathlib import Path
src=Path('../V6/model.py').read_text(encoding='utf8').split("if __name__")[0]
src=src.replace("importBrep(str(i)+'.brep')","importBrep('../V6/'+str(i)+'.brep')").replace("v4[:v4.index('# aluminium')]","v4[:v4.index('# aluminium')].replace('a-.32','a+45-.32')")
exec(src)
P=(-127.95,-75.05,0)
old=parts;parts=[]
for g,n,k,s in old:
 if n in ['Bed','Yaw_base','Rail_pedestal'] or n.startswith('Foot'):continue
 if g in ['rail','yaw','tip','force']:s=s.translate((-52.95,-R-.05,0))
 else:s=turn(s,-45).translate(P)
 add(g,n,k,s)
for i in range(9,22):
 s=c.Shape.importBrep(str(i)+'.brep').rotate((0,0,0),(1,0,0),90)
 add('original','R2_'+str(i),'8299ad' if i in [9,10,12] else '435365',s)
add('adapter','Load_mount','8399ad',disk(-202.95,-.05,-15,51,15))
add('adapter','Pivot_mount','8399ad',disk(P[0],P[1],-15,47,15))
add('adapter','Original_shim','879aab',box(-40,0,-15,188,53,13,3))
def brick(g,n,k,x,X,y,Y,z,Z):
 add(g,n,k,box((x+X)/2,(y+Y)/2,z,X-x,Y-y,Z-z))
grey='ccd6df';wall='9fb2c3'
brick('floor','Bottom',grey,-380,68,-167,133,-18,-15)
brick('walls','Left',grey,-380,-377,-167,133,-15,280)
brick('walls','Right',grey,65,68,-167,133,-15,280)
back=box(-156,131.5,-15,442,3,295)
for z in [22,42,65,80,95,110,125,140,155,170,185]:
 back=back.cut(box(-53,132,z,74 if z<60 else 14,8,6,1))
add('walls','Back_reference',wall,back)
brick('roof','Ceiling',grey,-380,68,-167,133,280,283)
# enclosure outer skin, approximate return faces
lid=box(-130.5,8.5,304,499,351,3)
for x in [-285,-40]:lid=lid.cut(box(x,-151,303,86,36,6))
add('skin','Cowl_top',wall,lid)
brick('skin','Cowl_right',wall,116,119,-167,184,-18,304)
brick('skin','Cowl_rear',wall,-380,116,181,184,-18,304)
brick('skin','Right_return',grey,68,116,-167,-164,-18,304)
brick('skin','Left_return',grey,-380,-377,133,181,-18,304)
for x in [-285,-40]:
 add('hinge','Hinge_leaf'+str(x),'748b9f',box(x,-168,262.65,75,2,20))
 add('hinge','Hinge_pin'+str(x),'526477',c.Solid.makeCylinder(4.65,75,c.Vector(x-37.5,-171.65,283),c.Vector(1,0,0)))
# Bounds from saved component coordinates x,y,z -> x,-z,y
for idx,line in enumerate(Path('components.txt').read_text(encoding='utf-8-sig').splitlines(),1):
 if idx not in range(51,60):continue
 raw,tr=line.split(' T ');lo=list(map(float,raw.split()[-6:]));mat=list(map(float,tr.split()[:12]))
 q=[[1000*(sum(t[j]*mat[3*j+i] for j in range(3))+mat[9+i]) for i in range(3)] for t in __import__('itertools').product(*zip(lo[:3],lo[3:]))]
 (x,X),(z,Z),(y,Y)=[(min(l),max(l)) for l in zip(*q)]
 brick('pcb' if idx<56 else 'optics','Envelope_'+str(idx),'147967' if idx in (51,57) else 'eeb852' if idx==59 else '586f86',x,X,-Y,-y,z,Z)
def pose(s,g,a,t):
 angle=a if g=='arm' else t if g=='tray' else 0
 return turn(s,angle,P[:2]) if angle else s
if __name__ == "__main__": pass
