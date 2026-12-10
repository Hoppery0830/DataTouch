from pathlib import Path
import csv,struct,math,json,hashlib,shutil,zipfile
from collections import Counter
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型');w=b/'STL整理记录_20261106';out=b/'最新STL_20261106';old=b/'新建零件_STL_20261021'
rows=list(csv.DictReader((old/'导出清单.csv').open(encoding='utf-8-sig')))
def inspect(p):
 data=p.read_bytes();assert len(data)>=84
 n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+50*n
 lo=[math.inf]*3;hi=[-math.inf]*3;edges=Counter()
 for i in range(n):
  a=struct.unpack_from('<12fH',data,84+50*i);v=[tuple(a[j:j+3]) for j in (3,6,9)]
  for pt in v:
   assert all(math.isfinite(x) for x in pt)
   for k in range(3):lo[k]=min(lo[k],pt[k]);hi[k]=max(hi[k],pt[k])
  q=[tuple(round(x,4) for x in pt) for pt in v]
  if len(set(q))==3:
   for x,y in ((q[0],q[1]),(q[1],q[2]),(q[2],q[0])):edges[tuple(sorted((x,y)))]+=1
 return n,[round(hi[k]-lo[k],4) for k in range(3)],sum(c!=2 for c in edges.values())
results=[]
for row in rows:
 source=Path(row['源文件']);p=w/'STL'/(source.stem+'.STL');assert p.exists(),p
 n,size,bad=inspect(p)
 group='02_参考占位_不用于加工' if row['文件'].startswith('参考') else '01_结构件'
 results.append(dict(file=group+'/'+p.name,source=str(source),source_mtime=source.stat().st_mtime,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),triangles=n,size_mm=size,non_two_adjacent_edges_at_0p0001mm=bad,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),old_file=row['文件'],byte_identical_to_previous=p.read_bytes()==(old/row['文件']).read_bytes()))
assert not out.exists(),'Output already exists; review before overwrite'
for r in results:
 dst=out/r['file'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(w/'STL'/dst.name,dst);assert hashlib.sha256(dst.read_bytes()).hexdigest()==r['sha256']
(out/'文件来源与校验.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 最新 STL 整理包 — 2026-11-06','','本目录包含此前集中清单中的 11 个结构件和 8 个参考占位件，全部从现存原生 SLDPRT 重新导出。未改变零件设计；原模型和旧 STL 目录保留。','','对应布局：215 mm 底板、侧下电控舱、灯架左置、80×80 mm 摄像头板占位。对应整机文件最后保存于 2026-10-29；本包不包含电机、导轨、传感器等采购件 STL，也不声称是整机所有零件的制造 BOM。','','## 使用方式','','- 需要结构件 STL：进入 01_结构件。','- PCB、摄像头板、灯板、电源外形和绑带示意：放在 02_参考占位_不用于加工。','- 旧 300 mm 底板、右置灯架龙门架、后挂支架等历史方案不混入本目录。','- 原来的 30mm底座_M4连接孔.STL 在本包中按源件命名为 滑台支架_新增四个M3直连通孔.STL。','','单位为 mm，二进制 STL，SolidWorks 精细质量。尺寸按零件原生坐标列出，不是打印摆放方向。此整理不新增强度、打印工艺或运动验证。底板 215 mm 在 220 mm 平台上的边缘余量需在切片时核对。','','## 文件清单','','| 类别 | 文件 | XYZ 包围盒 mm | 三角面数 |','|---|---|---|---|']
for r in results:lines.append('|'+('参考占位' if r['file'].startswith('02') else '结构件')+'|'+Path(r['file']).name+'|'+' × '.join(f'{x:g}' for x in r['size_mm'])+'|'+str(r['triangles'])+'|')
lines+=['','## 核验记录','','已检查二进制长度、坐标有效性、包围盒尺寸及复制 SHA-256；原生实体导出前 Check2 检查通过。网格邻接检查采用 0.0001 mm 坐标量化，未修改导出网格。多实体占位件可能包含互相接触的体，邻接结果见 JSON。','源文件路径、源文件 SHA-256、STL SHA-256 及与上次 STL 的字节比较均在 文件来源与校验.json。字节不同不单独作为设计已修改的证据。']
(out/'先看这里.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
shutil.copy2(w/'导出日志.txt',out/'导出日志.txt')
zpath=b/'最新STL_20261106.zip';assert not zpath.exists()
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for p in out.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(b))
with zipfile.ZipFile(zpath) as z:assert z.testzip() is None
print(json.dumps({'files':len(results),'structure':sum(r['file'].startswith('01') for r in results),'reference':sum(r['file'].startswith('02') for r in results),'changed_bytes':sum(not r['byte_identical_to_previous'] for r in results),'adjacency_flags':[(r['file'],r['non_two_adjacent_edges_at_0p0001mm']) for r in results if r['non_two_adjacent_edges_at_0p0001mm']],'zip_bytes':zpath.stat().st_size},ensure_ascii=False))
