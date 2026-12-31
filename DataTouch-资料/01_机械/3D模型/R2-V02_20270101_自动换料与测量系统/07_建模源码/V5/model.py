from pathlib import Path
src=Path('../V4/model.py').read_text(encoding='utf8')
exec(src[:src.index('for i in (1,2,3')])
gold='dfa126';navy='23486a';steel='68829a'
exec(src[src.index('frame=d('):src.index("add('tray','Light_frame'")])
exec(src[src.index("add('piezo'"):src.index("add('tray','Top'")])
# nominal compressed fabric thickness
th=.5; z=151.5+th
upper=d(0,0,z+.6,68,3).union(b(0,0,z,94,94,.6,9)).cut(b(0,0,151,80,80,7,4))
for a in [0,180]:
 post=W('YZ',origin=(-5,0,0)).polyline([(60,151.5),(63.5,151.5),(63.5,z+5.9),(60.7,z+5.9),(58.7,z+4.25),(58.7,z+3.6),(60,z+3.6)]).close().extrude(10)
 frame=frame.union(rot(post,a))
 slot=b(-7,58.7,z,32,10.8,6,1)
 tongue=b(-8.5,58.5,z+.6,31,2.2,3,.55).union(b(0,57.0,z+3.6,12,2.6,2.7,.65))
 upper=upper.cut(rot(slot,a)).union(rot(tongue,a))
add('base','Carrier_hooks','27a797',frame)
add('top','Snap_cover','245688',upper)
add('cloth','Textile','f6bd70',b(0,0,151.5,100,100,th,10))
ass=c.Assembly(name='V5')
data=[]
for i,(g,n,k,s) in enumerate(parts):
 assert len(s.Solids())==1,n
 for _,m,_,t in parts[:i]:
  if s.intersect(t).Volume()>.00001:print('OVERLAP',n,m)
 ass.add(s,name=n,color=c.Color(*[int(k[j:j+2],16)/255 for j in (0,2,4)]))
 v,f=s.tessellate(.04,.13)
 data.append([g,n,k,[round(q,4) for p in v for q in p.toTuple()],[j for t in f for j in t]])
ass.export('两件式样框.step')
print(len(parts),len(c.importers.importStep('两件式样框.step').val().Solids()))
Path('mesh.json').write_text(json.dumps(data,separators=(',',':')))
