import cadquery as c,json,math,os
from pathlib import Path
W=c.Workplane
parts=[]
def add(g,n,k,v):
 s=v.val() if isinstance(v,W) else v
 assert s.isValid(),n
 parts.append((g,n,k,s))
def d(x,y,z,r,h):return W().circle(r).extrude(h).translate((x,y,z))
def b(x,y,z,l,w,h,r=0):
 v=W().box(l,w,h,centered=(True,True,False))
 if r:v=v.edges('|Z').fillet(r)
 return v.translate((x,y,z))
def rot(s,a):return s.rotate((0,0,0),(0,0,1),a)
def arc(a):
 t=math.radians(a)
 return 51.5*math.cos(t),51.5*math.sin(t)
for i in (1,2,3,4,5,32,33,44,58,59):
 s=c.Shape.importBrep(str(i)+'.brep').rotate((0,0,0),(1,0,0),90).translate((52.95,.05,0))
 g='force' if i<=5 else 'tip' if i==32 else 'yaw'
 if i==32:s=s.translate((0,0,24))
 add(g,'R2_'+str(i),{1:'28789a',2:'8bb4c3',4:'eb9741',5:'e8b967',32:'d48531',44:'25394b',33:'43546a'}.get(i,'879bac'),s)
gold='e2a12e';teal='138577';navy='233e58';steel='8499a9'
plate=d(0,0,132.5,22,3).union(b(0,0,132.5,22,124,3,10)).union(b(0,0,132.5,122,40,3,6))
for a in range(30,390,60):plate=plate.cut(rot(d(15,0,132,1.5,5),a-.32))
for y in [-15,15]:
 plate=plate.cut(d(55,y,132,1.5,5))
add('plate','Carrier',teal,plate)
for i,y in enumerate([-51.5,51.5]):
 def D(r,z,h):return d(0,y,z,r,h)
 add('cup',f'Yoke{i}',navy,D(9.5,135.5,12).cut(D(7.6,137.5,11)).union(D(3.85,137.5,10)))
 add('coil',f'Coil{i}','ce7439',D(7.4,137.7,9.3).cut(D(4.1,137,11)))
for i,(x,y) in enumerate([(-54,-14),(-54,14),(44,16)]):
 add('plate',f'Skid{i}','51617a',d(x,y,135.5,3,12))
for i,y in enumerate([-15,15]):
 add('pin',f'Insulator{i}',navy,d(55,y,135.5,3.1,9).cut(d(55,y,135,1.5,11)))
 add('pin',f'Contact{i}',gold,d(55,y,133,1.38,11.5).union(d(55,y,144.5,1,2)).union(W().sphere(1).translate((55,y,146.5))))
# aluminium cassette. two steel keeper plates, two ferrous side inserts
frame=d(0,0,147.5,68,4).cut(b(0,0,147,80,80,7,4))
for i,y in enumerate([-51.5,51.5]):
 keeper=d(0,y,147.5,10.6,1.5)
 frame=frame.cut(keeper)
 add('tray',f'Keeper{i}',steel,keeper)
for i,a in enumerate([140,220]):
 insert=rot(b(65,0,147.5,10,13,4),a).intersect(d(0,0,147.5,68,4))
 frame=frame.cut(insert)
 add('tray',f'Side{i}',navy,insert)
frame=frame.cut(d(53,0,147,10.6,2.4))
for i,y in enumerate([-15,15]):
 lane=b(59,y,147.5,20,8,.55).intersect(d(0,0,147,68,2))
 frame=frame.cut(lane)
 pad=b(55,y,147.5,7,5,.12,.6)
 add('pad',f'Flex{i}','196653',lane.cut(pad))
 add('pad',f'Gold{i}',gold,pad)
add('tray','Light_frame','c0ced8',frame)
add('piezo','Brass_disc',gold,d(53,0,149.18,10,.22))
add('piezo','PZT','fff2ce',d(53,0,148.93,7,.25))
add('tray','Top','3c5e80',d(0,0,152,68,3).cut(b(0,0,151,80,80,6,4)))
add('fabric','Cloth','e3bc88',b(0,0,151.5,100,100,.5))
if __name__ == "__main__": pass
