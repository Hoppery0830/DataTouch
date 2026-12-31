import cadquery as c, json,math,os,pathlib
from math import sin,cos,radians as rad
W=c.Workplane
R=150/2**.5
navy='164878'; blue='286caa'; brass='f3a023'; dark='253b50'; silver='acbfd0'; teal='159889'; red='e6533a'
parts=[]
def add(group,name,col,obj):
 s=obj.val() if isinstance(obj,W) else obj
 assert s.isValid(),name
 parts.append((group,name,col,s))
def box(x,y,z,l,w,h,r=0):
 a=W().box(l,w,h,centered=(True,True,False))
 if r:a=a.edges('|Z').fillet(r)
 return a.translate((x,y,z))
def disk(x,y,z,r,h):
 return W().circle(r).extrude(h).translate((x,y,z))
def xy(r,a):return (r*cos(rad(a)),r*sin(rad(a)))
def sector(r,t,a,b,z,h,y=R):
 m=(a+b)/2
 return W().moveTo(*xy(t,a)).threePointArc(xy(t,m),xy(t,b)).lineTo(*xy(r,b)).threePointArc(xy(r,m),xy(r,a)).close().extrude(h).translate((0,y,z))
def turn(s,a,p=(0,0)):
 return s.rotate((*p,0),(*p,1),a)
add('base','Bed','dce6ee',box(-55,55,-8,298,298,8,18))
for i,(x,y) in enumerate([(-R,0),(0,R)]):
 col=teal if i else '557891'
 for j,(r,z,h,k) in enumerate([(49,0,6,dark),(38,6,26,col),(31,32,12,silver),(62 if i else 55,44,4.2 if i else 11,col)]):
  add('base',f'Station{i}_{j}',k,disk(x,y,z,r,h).edges().fillet(.6))
 if not i:
  for j,(u,v) in enumerate([(-14,47),(-14,-47),(14,47),(14,-47)]):
   add('base',f'Pad{j}',silver,disk(x+u,y+v,55,5,5.2))
 if i:
  for j in range(4):
   dx,dy=xy(51.5,j*90)
   xx,yy=x+dx,y+dy
   def D(r,z,h):return disk(xx,yy,z,r,h)
   pot=D(9.5,48.2,12).cut(D(7.6,50.2,11)).union(D(3.85,50,10.2))
   add('pot',f'Cup{j}',dark,pot)
   add('coil',f'Winding{j}','c77837',D(7.3,50.5,9.1).cut(D(4.2,50,11)))
   add('cap',f'Potting{j}','6f8998',D(7.6,59.6,.42).cut(D(3.85,59,2)))
for j,(x,y) in enumerate([(-184,184),(-184,-74),(75,184),(75,-74)]):
 add('base',f'Bolt{j}',dark,disk(x,y,0,4,1).faces('>Z').workplane().polygon(6,4).cutBlind(-.8))
add('base','Motor',dark,box(0,0,0,48,48,33,4))
add('base','Flange',silver,disk(0,0,33,23,4))
add('arm','Motor_shaft',silver,disk(0,0,37,7,16))
add('arm','Solid_hub',navy,disk(0,0,37,34,15.5).cut(disk(0,0,36,7,19)))
for a in range(0,360,90):
 add('arm',f'Screw{a}',silver,disk(*xy(18,a),52.5,3,1.5).faces('>Z').workplane().polygon(6,3).cutBlind(-1))
add('arm','Neck',blue,box(-10,29,52.5,16,14,7.8,2))
add('arm','Carrier',navy,sector(73,85,100,269,60.3,10.7))
add('arm','Ledge',blue,sector(65,85,84,115,57,3.2))
add('arm','Ledge2',blue,sector(65,85,250,276,57,3.2).cut(box(-10,29,52.5,16,14,7.8,2)))
for i,a in enumerate([140,220]):
 add('arm',f'Magnet{i}',red,sector(70.3,76,a-4,a+4,60.7,3.2).cut(sector(73,77,a-5,a+5,60,10)))
add('tray','Steel_armature',dark,disk(0,R,60.2,70,4).cut(box(0,R,59,80,80,8,4)))
add('tray','Clamp','c8d4df',disk(0,R,64.2,70,6).cut(box(0,R,63,80,80,10,4)).edges('>Z').fillet(.8))
add('tray','Textile','e6bd84',box(0,R,67,80,80,1,4))
if __name__ == "__main__": pass
