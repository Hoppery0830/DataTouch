from pathlib import Path
exec(Path('layout.py').read_text().replace('exec(src7)',"exec(src7.replace('a+45-.32','a-.32'))"))
x=-52.95;y=-.05
old=parts;parts=[]
for g,n,k,s in old:
 if g in ('base','arm') or n in ('Load_mount','Pivot_mount'):continue
 if g in ('tray','plate','coil','cup','pin'):s=turn(s,45,(x,y))
 if n=='Left':s=s.cut(box(-379,0,129,12,226,43,2).val())
 if n=='Right':s=s.cut(box(66,-121,68,12,82,126).val()).cut(box(66,97,129,12,34,67,2).val())
 if n=='Carrier_hooks':
  for a in [-12,12]:s=s.cut(d(x-47,y+a,147,1.85,3).val())
 add(g,n,k,s)
for a in [-12,12]:
 add('plate','Locator'+str(a),'e4a541',d(x-47,y+a,135.5,2.6,12).union(W().newObject([c.Solid.makeCone(1.6,.8,1.8,(x-47,y+a,147.5))])))
def B(g,n,k,l,r,u,v,z,h):brick(g,n,k,l,r,u,v,z,z+h)
def cyl(x,y,z,r,h):return c.Solid.makeCylinder(r,h,(x,y,z),(0,1,0))
blue='1967ab';sl='36516c';gold='fba735'
# front crossbeam and paired sides
B('drive','Tie',sl,-169,-159,-86,86,145,18)
fork=box(-134,0,137,12,162,16,3)
for i in [-1,1]:
 def S(g,n,k,l,r,u,v,z,h):B(g,n+str(i),k,l,r,*sorted((u*i,v*i)),z,h)
 # MGN12C maximum envelope; rail extends into the rear service space
 def bore(xx,a,b,zz,r):return cyl(xx,min(a*i,b*i),zz,r,b-a)
 railbar=box(-132.5,101*i,144,485,8,12)
 holes=[-357.5+25*j for j in range(19)]
 cutters=[]
 for xx in holes:
  cutters += [bore(xx,96,101.5,150,3),bore(xx,101.5,106,150,1.75)]
 railbar=railbar.val().cut(*cutters)
 add('fixed','MGN12_Rail'+str(i),'a5b7c7',railbar)
 block=box(82.5,97*i,136.5,35.1,10,27,1).cut(box(82.5,100*i,143.9,39,6.2,12.2))
 p=box(-34,89*i,134,274,6,32)
 for xx in [72.5,92.5]:
  for zz in [142.5,157.5]:
   block=block.cut(bore(xx,91,95.5,zz,1.5))
   p=p.cut(bore(xx,85,93,zz,1.7)).cut(bore(xx,85,89.4,zz,3))
 add('drive','MGN12C_Block'+str(i),'e98925',block)
 for j,a in enumerate([-108,-10]):
  # slot through side plate
  slot=W('XZ',origin=(a+8.5,89*i,148.4)).slot2D(math.hypot(23,9.2)+8.2,8.2,math.degrees(math.atan(.4))).extrude(6,both=True)
  p=p.cut(slot)
  add('fork',f'Roller{i}_{j}',gold,cyl(a,min(85.8*i,91.8*i),145,4,6))
  add('fork',f'Axle{i}_{j}',sl,cyl(a,min(74*i,85.8*i),145,2,11.8))
 add('drive','Cam'+str(i),'355b78',p)
 # one U body, lower guide tongue and counterbored pin seat
 beam=box(-40,76.5*i,137,188,9,16).union(box(45,76.5*i,123,18,9,14))
 seat=cyl(45,min(74*i,85.5*i),129,2,11.5)
 for a in [-108,-10]:beam=beam.cut(cyl(a,min(74*i,85.8*i),145,2,11.8))
 fork=fork.union(beam.cut(seat))
 add('fork','GuidePin'+str(i),'ff9633',seat)
 # bent side member with integrated lower track
 tr=box(-157,83.5*i,121,436,3,21)
 hor=W('XZ',origin=(-161,83.5*i,137)).slot2D(416.24,4.24).extrude(4,both=True)
 vert=W('XZ',origin=(45,83.5*i,132.4)).slot2D(13.44,4.24,90).extrude(4,both=True)
 # integral frame side member with return shelf and slot
 web=box(-157,106.5*i,-15,436,3,182)
 for xx in [-266,-48]:
  web=web.cut(W('XZ',origin=(xx,106.5*i,56)).rect(178,100).extrude(5,both=True).edges('|Y').fillet(12))
 web=web.union(box(85.5,106.5*i,134,49,3,33))
 web=web.cut(c.Compound.makeCompound([bore(xx,104,109,150,1.5) for xx in holes]))
 shelf=box(-157,95*i,121,436,20,3)
 foot=box(-157,95*i,-15,436,20,3)
 frame=web.union(shelf).union(foot).union(tr.cut(hor).cut(vert))
 if i==1:
  for X in [-348,-338,33,43]:frame=frame.cut(bore(X,104,109,115,1.5))
 assert len(frame.val().Solids())==1
 add('fixed','Track'+str(i),'52848a',frame)
 # undercut support and shallow retaining lips
 led=d(x,y,142.5,76,3).intersect(box(x,69*i,142,78,14,5))
 lip=d(x,y,145.5,76,1.6).cut(d(x,y,145,68.6,3)).intersect(box(x,69*i,145,78,14,3))
 fork=fork.union(led.union(lip).cut(box(x,79*i,141,90,14,9)).translate((0,0,-3)))
assert len(fork.val().Solids())==1
add('fork','Monofork',blue,fork)
# independent end stops, threaded interfaces represented as pitch-free cylinders
def rod(a,b,r):return c.Solid.makeCylinder(r,b-a,(a,102,183),(1,0,0))
def nut(a,b):
 return W('YZ',origin=(a,102,183)).polygon(6,9.2376).extrude(b-a).cut(rod(a-1,b+1,2.5))
for label,A,B1,low,hi,j1,j2,center in [('Front',-369,-361,-375,-353,-373,-369,-365),('Rear',96,104,85,111,104,108,100)]:
 ear=box(center,104,167,8,16,24).union(box(center,110,153,16,4,17)).cut(rod(A-1,B1+1,2.5))
 for xx in [center-4,center+4]:
  ear=ear.cut(cyl(xx,107,160,1.7,7))
  add('fixed',label+'Bolt'+str(xx),'8a9bae',cyl(xx,106,160,1.5,6).fuse(cyl(xx,112,160,2.75,3)))
 add('fixed',label+'StopBase','ce6836',ear)
 screw=rod(low,hi,2.5)
 socket=W('YZ',origin=((low-.1 if label=='Front' else hi-3),102,183)).polygon(6,2.89).extrude(3.1)
 add('fixed',label+'M5','edac32',screw.cut(socket.val()))
 add('fixed',label+'LockNut','b4bdc8',nut(j1,j2))
add('drive','Striker','ed9b25',box(81,89,166,8,6,24).union(box(81,100,174,8,16,16)))
# 35-40 body, end caps, approximate driver and plugs
black='233245';mint='148273';al='aabccc'
def cap(z,h):return box(90,-135,z,35,35,h,3)
add('fixed','ZDT35_40_Stack',black,cap(100,28))
add('fixed','ZDT35_40_Back',al,cap(94,6))
face=cap(128,6).union(d(90,-135,134,11,2))
mount=box(91,-135,134,42,42,4,2).cut(d(90,-135,133,11.4,7))
for X in [77,103]:
 for Y in [-148,-122]:
  face=face.cut(d(X,Y,129,1.5,6))
  mount=mount.cut(d(X,Y,133,1.7,7))
  add('fixed',f'ZDT_M3_{X}_{Y}',sl,d(X,Y,130,1.5,8).union(d(X,Y,138,2.75,2.8)))
add('fixed','ZDT35_40_Front',al,face)
add('fixed','ZDT_Shaft',al,d(90,-135,136,2.5,22))
add('fixed','ZDT_Encoder','c8a557',d(90,-135,91.5,2.5,2.5))
add('fixed','X35S_V2_PCB_approx',mint,box(90,-135,89,35,35,1.6,2))
add('fixed','X35S_V2_Cover',black,cap(78,11))
add('fixed','X35S_Display','427a98',box(90,-135,77.5,18,10,.5))
for X in [77,103]:
 for Y in [-148,-122]:add('fixed',f'X35_post_{X}_{Y}',gold,d(X,Y,90.6,2,3.4))
for j,Y in enumerate([-142,-127]):
 add('fixed','X35_Connector'+str(j),'e1e8ec',box(66.5,Y,80,12,11,8,1))
 add('fixed','X35_CableExit'+str(j),black, c.Solid.makeCylinder(2,11.5,(49,Y,84),(1,0,0)))
Rbelt=20/math.pi
for a in [-365,90]:
 wheel=d(a,-135,147,5.86,8).union(d(a,-135,146,8 if a<0 else 9,1)).union(d(a,-135,155,8 if a<0 else 9,1))
 if a>0:wheel=wheel.union(d(a,-135,139,6,7))
 add('fixed','Pulley20_'+str(a),gold,wheel.cut(d(a,-135,138,2.5,20)))
belt=W().center(-137.5,-135).slot2D(455+2*(Rbelt+.6),2*(Rbelt+.6)).extrude(6).cut(W().center(-137.5,-135).slot2D(455+2*(Rbelt-.5),2*(Rbelt-.5)).extrude(6)).translate((0,0,148))
add('fixed','Belt950','203442',belt)
def offset(g,q):
 h=min(q*.4,8);u=max(q-20,0)
 return {'mid':(-q/2,0,0),'drive':(-q,0,0),'fork':(-u,0,h),'tray':(-u,0,max(h-5,0))}.get(g,(0,0,0))
