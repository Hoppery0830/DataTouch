from pathlib import Path
import struct, math, csv, shutil, hashlib, json
from collections import Counter
base=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型')
work=base/'STL同步_侧舱灯架左置_20261024'
root=base/'新建零件_STL_20261021'
sources=[Path(x) for x in (work/'新建零件清单.txt').read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def inspect(p):
 b=p.read_bytes(); n=struct.unpack_from('<I',b,80)[0]; assert len(b)==84+50*n,(p,'length')
 lo=[float('inf')]*3; hi=[-float('inf')]*3; edges=Counter(); volume=0
 for i in range(n):
  vals=struct.unpack_from('<12fH',b,84+50*i); vv=[tuple(vals[j:j+3]) for j in (3,6,9)]
  for v in vv:
   assert all(math.isfinite(c) for c in v)
   for k in range(3):lo[k]=min(lo[k],v[k]);hi[k]=max(hi[k],v[k])
  weld=[tuple(round(x,4) for x in v) for v in vv]
  if len(set(weld))==3:
   for a,c in ((weld[0],weld[1]),(weld[1],weld[2]),(weld[2],weld[0])):edges[tuple(sorted((a,c)))]+=1
  a,c,d=vv;volume+=(a[0]*(c[1]*d[2]-c[2]*d[1])+a[1]*(c[2]*d[0]-c[0]*d[2])+a[2]*(c[0]*d[1]-c[1]*d[0]))/6
 bad=sum(v!=2 for v in edges.values());assert bad==0,(p,'nonmanifold',bad)
 return dict(triangles=n,size=[hi[i]-lo[i] for i in range(3)],volume=abs(volume),bad_edges=bad)
checks={}
for s in sources:checks[s.stem]=inspect(work/'STL'/(s.stem+'.STL'))
assert all(abs(a-b)<.001 for a,b in zip(checks[sources[0].stem]['size'],[215,215,8]))
assert all(abs(a-b)<.001 for a,b in zip(checks[sources[-1].stem]['size'],[80,80,1.6]))
archive=root/'历史备份_20261024_侧舱灯架左置同步前'
assert not archive.exists(), 'Archive already exists; inspect before retry'
archive.mkdir()
for name in ['导出清单.csv','说明.md']:
 if (root/name).exists():shutil.copy2(root/name,archive/name)
rows=list(csv.DictReader((root/'导出清单.csv').open(encoding='utf-8-sig',newline='')))
retired=['底板_300x300x8_安装孔槽及理线孔.STL','龙门架_补光灯孔右移5mm.STL','JSL电源托座_160x40_底部穿带.STL','参考占位_非加工件/电源可拆绑带_示意包络.STL']
for rel in retired:
 p=root/rel
 if p.exists():
  dst=archive/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(p),str(dst))
rows=[r for r in rows if r['文件'].lower() not in {x.lower() for x in retired}]
for name in ['补光灯板_外形占位_厚度暂定.STL','摄像头板_外形占位_厚度暂定.STL']:
 p=root/name; target=root/'参考占位_非加工件'/name
 if p.exists():
  assert not target.exists();shutil.move(str(p),str(target))
 for r in rows:
  if r['文件'].lower()==name.lower():r['文件']='参考占位_非加工件/'+name
for i,s in enumerate(sources):
 rel=('参考占位_非加工件/' if i>=3 else '')+s.stem+'.STL'
 target=root/rel; assert not target.exists(),str(target)
 shutil.copy2(work/'STL'/target.name,target)
 assert hashlib.sha256(target.read_bytes()).digest()==hashlib.sha256((work/'STL'/target.name).read_bytes()).digest()
 v=checks[s.stem];rows.append(dict(zip(['文件','三角面数','X尺寸mm','Y尺寸mm','Z尺寸mm','源文件'],[rel,str(v['triangles']),*[f'{x:.4f}' for x in v['size']],str(s)])))
# Include the existing slider support in the inventory if the previous list omitted it.
p=root/'30mm底座_M4连接孔.STL'
if p.exists() and not any(r['文件'].lower()==p.name.lower() for r in rows):
 v=inspect(p);s=base/'电控盒与电源托座_20261022'/'滑台支架_新增四个M3直连通孔.SLDPRT'
 rows.append(dict(zip(['文件','三角面数','X尺寸mm','Y尺寸mm','Z尺寸mm','源文件'],[p.name,str(v['triangles']),*[f'{x:.4f}' for x in v['size']],str(s)])))
for r in rows:assert (root/r['文件']).is_file(),r['文件']
with (root/'导出清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['文件','三角面数','X尺寸mm','Y尺寸mm','Z尺寸mm','源文件']);writer.writeheader();writer.writerows(rows)
(work/'验证结果.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False,indent=2));print('SYNC_COMPLETE',len(rows))

