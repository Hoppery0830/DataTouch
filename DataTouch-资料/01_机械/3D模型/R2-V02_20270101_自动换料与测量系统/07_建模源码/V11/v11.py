from base import *
parts=[('tip',n,k,s.translate((0,0,30))) if n=='Table_Z_29' else (g,n,k,s) for g,n,k,s in parts]
spin={'tray','plate','pin','cup','coil','force'}
def rotates(g,n):return g in spin or n in ['Table_R2_58','Table_R2_59']
dz=min(s.BoundingBox().zmin for g,n,k,s in parts if n=='Table_R2_32')-152
print('tip descent',dz,flush=True)
def pose(g,n,s,q,a,t,actual=False):
 if g=='tip':return s.translate((0,0,-t*dz))
 if a and rotates(g,n):return turn(s,a,(x,y))
 return s.translate(offset(g,q))
def check():
 for q,a,t in [(q,0,0) for q in (0,4,7.5,12,12.5,16,20,25,65,84,98,144,240,325,375,410,430)]+[(0,0,t) for t in [.25,.5,.75,1]]+[(0,a,1) for a in range(-30,31,5) if a]:
  objs=[]
  for g,n,k,s in parts:
   obj=pose(g,n,s,q,a,t)
   bb=obj.BoundingBox()
   grp='rot' if rotates(g,n) and a else 'tip' if g=='tip' else g if g in ('fork','tray','drive','spring','mid') else 'stat'
   for j,m,v,other,g2 in objs:
    if a and 'rot' not in (j,grp):continue
    if t and not a and {j,grp}.isdisjoint({"fork","drive"}) and "fixed" not in (g,g2):continue
    if not a and t and 'tip' not in (j,grp):continue
    if q>20 and q!=430 and {j,grp}=={'drive','fork'}:continue
    if a and {j,grp}.isdisjoint({"fork","drive"}) and "fixed" not in (g,g2):continue
    if q and not {j,grp}.intersection(['fork','tray','drive','spring','mid']):continue
    if j==grp and (q or a or t or j in ('tray','tip') or (j=='stat' and 'fixed' not in (g,g2))):continue
    if any(min(getattr(bb,u+'max'),getattr(other,u+'max'))-max(getattr(bb,u+'min'),getattr(other,u+'min'))<.0001 for u in 'xyz'):continue
    vol=obj.intersect(v).Volume()
    if vol>.0001:print('CLASH',q,a,t,m,n,round(vol,5),flush=True)
   objs.append((grp,n,obj,bb,g))
  print('checked',q,a,t,flush=True)
def export():
 data=[]
 for g,n,k,s in parts:
  v,f=s.tessellate(.10,.24)
  data.append([g,n,k,[round(r,4) for p in v for r in p.toTuple()],[r for tri in f for r in tri]])
 Path('data.json').write_text(json.dumps(data,separators=(',',':')))
 for g,n,k,s in parts:
  if n in ['Monofork','Track-1','Cam-1']:c.exporters.export(s,n+'.step')
 for q,a,t,name in [(0,30,1,'scan'),(430,0,0,'load'),(0,0,0,'home')]:
  ass=c.Assembly(name='V11')
  for g,n,k,s in parts:
   ass.add(pose(g,n,s,q,a,t,True),name=n,color=c.Color(*[int(k[j:j+2],16)/255 for j in (0,2,4)]))
  ass.export(name+'.step')
  print(name,len(parts),flush=True)
if __name__=='__main__':
 import sys
 if 'check' in sys.argv:check()
 else:export()
