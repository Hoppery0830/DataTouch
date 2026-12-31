from base import *
src=Path('../V11/v11.py').read_text(encoding='utf-8-sig')
exec(src[src.index("parts=["):src.index("def check")])
old=parts;parts=[]
def add(g,n,k,v):
 s=v.val() if isinstance(v,W) else v
 assert s.isValid(),n
 parts.append((g,n,k,s))
for g,n,k,s in old:
 if g in ('cup','coil'):continue
 if n=='Table_Carrier':
  for i,dy in enumerate([-51.5,51.5]):
   boss=d(x,y+dy,135.5,5.5,11.2).union(d(x,y+dy,146.7,4.6,.5)).cut(d(x,y+dy,145,3.1,4))
   # upper boss lip Z147.2, recessed magnet face Z147.0
   mag=d(x,y+dy,145,3,2)
   s=s.fuse(boss.val()).clean()
   add('plate','PM'+str(i),'ec583d',mag)
  assert len(s.Solids())==1
 add(g,n,k,s)
items={n:s for g,n,k,s in parts}
for i,dy in enumerate([-51.5,51.5]):
 mag=items['PM'+str(i)];keeper=items['Keeper'+str(i)]
 print('gap',mag.distance(keeper),'boss',items['Table_Carrier'].distance(keeper),flush=True)
 assert abs(mag.distance(keeper)-.5)<1e-5
 assert abs(items['Table_Carrier'].distance(keeper)-.3)<1e-5

src=src.replace('(0,4,7.5','(0,1,4,7.5').replace('(0,0,t) for t','(1,0,t) for t').replace('(0,a,1) for a','(1,a,1) for a').replace('if q and not {j,grp}', 'if q and not t and not {j,grp}').replace("if q>20", "if q and {j,grp}=={'drive','stat'} and (m.startswith('MGN12_Rail') or n.startswith('MGN12_Rail')):continue\n    if q>20")
src=src.replace("(0,30,1,'scan'),(430,0,0,'load'),(0,0,0,'home')","(1,30,1,'scan'),(428,0,0,'load'),(1,0,0,'home'),(0,0,0,'zero')")
src=src.replace('25,65,84,98,144,240,325,375,410,430','22,25,30,35,36,38,40,45,50,65,84,98,144,200,240,300,325,375,390,410,420,428,430')
src=src.replace('for q,a,t in','seen=set()\n for q,a,t in').replace('vol=obj.intersect(v).Volume()', '''key=(m,n,tuple(round(r1-r2,6) for r1,r2 in zip(obj.Center().toTuple(),v.Center().toTuple()))) if not a else (m,n,a)
    if key in seen:continue
    seen.add(key)
    vol=obj.intersect(v).Volume()''').replace('obj.Center().toTuple(),v.Center().toTuple()', '[getattr(bb,u+"min") for u in "xyz"],[getattr(other,u+"min") for u in "xyz"]')
exec(src[src.index('def check'):src.index('if __name__')].replace('V11','V16').replace("['Monofork','Track-1','Cam-1']","['Track1','MotorBracket','FrontStopBase','RearStopBase','Cam1']"))
import sys
old=parts;parts=[]
def put(g,n,s,k='89a5bc'):add(g,n,k,s)
def cut(n,*tools):items[n]=items[n].cut(*tools)
def pin(X,Y,Z,r,h):return d(X,Y,Z,r,h).val()
def vb(g,n,X,Y,Z,L,r=1.5):
 put(g,n,pin(X,Y,Z-L,r,L).fuse(pin(X,Y,Z,2.75,2.8)),'54687b')
def anchor(n,X,Y,Z=-12):
 cut(n,pin(X,Y,-16,1.7,Z+17))
 cut('Bottom',pin(X,Y,-19,1.5,5))
 vb('fixed',n+'Fix'+str(X)+'_'+str(Y),X,Y,Z,6)
items['Carrier_hooks']=items['Carrier_hooks'].fuse(items['Side0'],items['Side1']).clean()
items['Cam1']=items['Cam1'].fuse(items['Striker']).clean()
for n in ['Side0','Side1','Striker']:del items[n]
for Y in [-12,12]:
 if Y>0:
  for s in [-1,1]:cut('Locator12',box(x-47,y+Y+s*2,147.5,6,2,3).val())
for X in [-369,-361,96,104]:cut('Track1',cyl(X,104,160,1.5,5))
for i in [-1,1]:
 tr='Track'+str(i);cam='Cam'+str(i)
 def bar(X,a,b,Z,r):return cyl(X,min(i*a,i*b),Z,r,b-a)
 for X in [-359,-155,48]:anchor(tr,X,i*94)
 for X in [-357.5+25*j for j in range(19)]:put('fixed',f'RailBolt{i}_{X}',bar(X,101.5,109.5,150,1.5).fuse(bar(X,98.7,101.5,150,2.75)),'566379')
 for X in [72.5,92.5]:
  for Z in [142.5,157.5]:put('drive',f'SlideBolt{i}_{X}_{Z}',bar(X,89.4,95.4,Z,1.5).fuse(bar(X,86.6,89.4,Z,2.75)))
 for Z in [149,159]:
  cut(cam,bar(-164,85,93,Z,1.7))
  cut('Tie',bar(-164,78,87,Z,1.5))
  put('drive',f'TieBolt{i}_{Z}',bar(-164,80,92,Z,1.5).fuse(bar(-164,92,94.8,Z,2.75)))
 for j,X in enumerate([-108,-10]):
  r=f'Roller{i}_{j}'
  del items[r]
  items[f'Axle{i}_{j}']=bar(X,74,91.8,145,2).fuse(bar(X,81,85.8,145,2.6)).clean()
  for l in range(2):
   a=85.8+l*3
   put('fork',r+'_'+str(l),bar(X,a,a+3,145,4).cut(bar(X,a-.2,a+3.2,145,2)),'e8ac42' if not l else 'b57924')
# pedestal, slots through plate, wire channel
items['MotorStand']=box(46,-136,-15,26,40,149).cut(box(46,-136,12,29,32,106)).union(box(46,-137,-15,26,56,3)).val()
for Y in [-160,-112.3]:
 for X in [39,53]:anchor('MotorStand',X,Y)
mount=mount.union(box(52,-135,134,36,42,4))
for X in [40,52]:
 for Y in [-150,-120]:
  mount=mount.cut(W('XY',origin=(X-.5,Y,133)).slot2D(6.4,3.4).extrude(6))
  cut('MotorStand',pin(X,Y,127,1.5,8))
  vb('fixed',f'Tension{X}_{Y}',X,Y,138,10)
put('fixed','MotorBracket',mount,sl)
for j,Y in enumerate([-142,-127]):
 put('fixed','MotorLead'+str(j),c.Solid.makeCylinder(2,55,(-6,Y,84),(1,0,0)),'233245')
# front pedestal
items['IdlerFoot']=box(-364,-135,136,26,26,5).union(box(-364,-135,-15,8,26,151)).union(box(-364,-135,-15,26,26,3)).val()
for X in [-373,-355]:
 for Y in [-143,-127]:anchor('IdlerFoot',X,Y)
cut('IdlerFoot',pin(-365,-135,131,2.5,11))
put('fixed','IdlerAxle',d(-365,-135,132,2.5,24).union(d(-365,-135,141,3.4,5)).union(d(-365,-135,156,3.4,1.5)))
# belt clamp and inboard jaw, lower cross screw
items['Clamp']=box(78,-106,174,10,44,6).union(box(78,-89,166,10,6,8)).union(box(77.25,-125.517,141,4.5,4.966,33)).val()
items['Grip']=box(77.25,-130.9669,141,4.5,3.666,13).val()
for X in [76.25,78.25]:cut('Grip',box(X,-129.25,147.9,.95,1.05,6.2).val())
cut('Grip',cyl(77.25,-135,144,1.25,7))
cut('Clamp',cyl(77.25,-129,144,1.4,8))
put('drive','ClampScrew',cyl(77.25,-133,144,1.25,10).fuse(cyl(77.25,-123,144,2.25,2.4)))
for X in [75.5,80.5]:
 cut('Cam-1',pin(X,-89,159,1.25,8))
 cut('Clamp',pin(X,-89,165,1.4,16))
 put('drive','ClampBolt'+str(X),pin(X,-89,160,1.25,20).fuse(pin(X,-89,180,2.25,2.4)))
for n in ['Clamp','Grip']:put('drive',n,items[n],sl)
for n in ['IdlerFoot','MotorStand']:put('fixed',n,items[n],'447798')
for j,Y in enumerate([-15,15]):
 put('pin','ContactLead'+str(j),pin(x+55,y+Y,128,.55,5).fuse(c.Solid.makeCylinder(.55,13,(x+55,y+Y,128),(1,0,0))),'a94729')
for g,n,k,s in old:
 if n in items:put(g,n,items[n],k)
items={n:s for g,n,k,s in parts}
print('count',len(items),len(parts),flush=True)
for q in [0,1,428,430]:
 for n in ['Pulley20_-365','Pulley20_90']:
  print('gap',q,n,min(round(items[v].translate((-q,0,0)).distance(items[n]),4) for v in ['Grip','Clamp','ClampScrew']),flush=True)
if 'parts' in sys.argv:
 import re
 folder=Path('individual')
 folder.mkdir(exist_ok=True)
 groups={}
 for g,n,k,s in parts:
  key=n
  for pat in ['RailBolt','SlideBolt','TieBolt','Roller','Tension','ClampBolt','MotorLead','ContactLead','Table_Skid','Table_Insulator','Table_Contact','Keeper','Flex','Gold','PM','Hinge_leaf','Hinge_pin','MGN12_Rail','MGN12C_Block','Axle','GuidePin','X35_post','X35_Connector','X35_CableExit','ZDT_M3']:
   if n.startswith(pat):key=pat;break
  if 'Fix' in n:key='FootBolt'
  if re.match('(Front|Rear)Bolt',n):key='StopBolt'
  if n.endswith('LockNut'):key='LockNut'
  groups.setdefault(key,[]).append(n)
 for key,names in groups.items():
  shape=items[names[0]]
  assert all(abs(items[z].Volume()-shape.Volume())<.001 for z in names),key
  c.exporters.export(shape,str(folder/(key+'.step')))
 (folder/'groups.json').write_text(json.dumps(groups,indent=2))
 print(len(groups),'unique references')
elif 'check' in sys.argv:
 for dx in [-1,0,1,2]:
  wheel=items['Pulley20_90'].translate((dx,0,0))
  print('tension-setup',dx,[(v,round(items[v].distance(wheel),3),round(items[v].intersect(wheel).Volume(),4)) for v in ['Grip','Clamp','ClampScrew']],flush=True)
 check()
else:
 export()
 Path('custom').mkdir(exist_ok=True)
 for n in ['MotorStand','IdlerFoot','IdlerAxle','Clamp','Grip','Cam-1','Cam1','Track1','Track-1','Monofork','Carrier_hooks','Snap_cover','Locator12','Locator-12','MotorBracket','Tie','FrontStopBase','RearStopBase','Table_Carrier','Axle1_0','GuidePin1','Table_Insulator0','Keeper0','Table_Skid0','Left','Right','Bottom']:
  c.exporters.export(items[n],'custom/'+n+'.step')
