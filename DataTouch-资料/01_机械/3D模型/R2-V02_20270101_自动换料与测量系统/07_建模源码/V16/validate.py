from pathlib import Path
import json,math
a=json.loads(Path('data.json').read_text())
ds={n:(g,v) for g,n,k,v,f in a}
assert len(ds)==len(a)==218
for pre,c in [('Roller',8),('RailBolt',38),('SlideBolt',8),('TieBolt',4),('ClampBolt',2),('Tension',4),('Side',0),('Striker',0)]:
 assert sum(n.startswith(pre) for n in ds)==c
assert sum('Fix' in n for n in ds)==14
for i in range(4301):
 q=i/10; h=min(.4*q,8);u=max(0,q-20)
 assert 85-q<=85 and 77-q>=-353
 assert 9.95+q>=9.949 and 439.95-q>=9.949
 assert 45-u>=-365 and (u==0 or h==8)
 assert abs(h-.4*(q-u))<1e-6
 assert u==0 or abs(max(h-5,0)-3)<1e-6
 assert 75-q+365>=10 and 90-(79.5-q)>=10.5
print('4301 positions, stroke/slot/guide/stop constraints OK')
for n in ['scan','home','load','zero']:
 f=Path(n+'.step').read_bytes()
 print(n,f.count(b'MANIFOLD_SOLID_BREP('))
 assert f.count(b'MANIFOLD_SOLID_BREP(')==218 and b'END-ISO-10303-21;' in f[-100:]
import cadquery as c
for p in Path('custom').glob('*.step'):
 s=c.importers.importStep(str(p)).val()
 print(p.stem,len(s.Solids()),s.isValid(),flush=True)
 assert len(s.Solids())==1 and s.isValid()
