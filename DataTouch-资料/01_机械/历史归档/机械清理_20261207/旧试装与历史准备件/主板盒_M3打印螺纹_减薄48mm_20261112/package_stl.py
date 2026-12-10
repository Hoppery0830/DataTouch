from pathlib import Path
from collections import Counter
import struct, math, json, hashlib, shutil, zipfile, csv
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型')
w=b/'主板盒_M3打印螺纹_减薄48mm_20261112'
old=b/'最新STL_20261106'; out=b/'最新STL_20261113'
changes={
 '主板盒_竖式框架_126x132x53':'主板盒_框架42mm_M3打印螺纹',
 '主板盒_后盖与四柱':'主板盒_后盖_20mm四柱_M3打印螺纹',
 '主板盒_前盖_开关窗与通风':'主板盒_前盖_48mm版_通孔'}
def inspect(p):
 data=p.read_bytes(); n=struct.unpack_from('<I',data,80)[0]; assert len(data)==84+50*n
 lo=[math.inf]*3; hi=[-math.inf]*3; edges=Counter()
 for i in range(n):
  a=struct.unpack_from('<12fH',data,84+50*i); vv=[tuple(a[j:j+3]) for j in (3,6,9)]
  for v in vv:
   assert all(math.isfinite(x) for x in v)
   for k in range(3): lo[k]=min(lo[k],v[k]); hi[k]=max(hi[k],v[k])
  vv=[tuple(round(x,4) for x in v) for v in vv]
  if len(set(vv))==3:
   for x,y in ((vv[0],vv[1]),(vv[1],vv[2]),(vv[2],vv[0])):edges[tuple(sorted((x,y)))]+=1
 return dict(triangles=n,size_mm=[round(hi[i]-lo[i],4) for i in range(3)],adjacency_flags=sum(x!=2 for x in edges.values()),sha256=hashlib.sha256(data).hexdigest())
assert 'SLIM_PARTS_DONE' in (w/'盒体建模日志.txt').read_text(encoding='utf-8-sig')
assert 'collisions=0 failed=0' in (w/'干涉检查.txt').read_text(encoding='utf-8-sig')
assert 'ALL_THREADS_VERIFIED' in (w/'螺纹核验.txt').read_text(encoding='utf-8-sig')
assert 'STL_EXPORT_FINISHED' in (w/'导出日志.txt').read_text(encoding='utf-8-sig')
entries=[]
for r in json.loads((old/'文件来源与校验.json').read_text(encoding='utf-8')):
 name=Path(r['file']).stem
 if name in changes:
  name=changes[name]; p=w/'STL'/(name+'.STL'); rel='01_结构件/'+p.name; source=w/(name+'.SLDPRT')
 else:p=old/r['file']; rel=r['file']; source=Path(r['source'])
 entries.append(dict(file=rel,input=str(p),source=str(source),**inspect(p)))
p=w/'STL'/'M3打印螺纹_双端试件_12x12x20.STL'
entries.append(dict(file='03_先打印螺纹试件/'+p.name,input=str(p),source=str(w/(p.stem+'.SLDPRT')),**inspect(p)))
for r in entries:
 assert r['adjacency_flags']==0,(r['file'],r['adjacency_flags'])
 if '框架42mm' in r['file']:assert r['size_mm']==[154.0,132.0,42.0] and r['triangles']>5000
 if '20mm四柱' in r['file']:assert r['size_mm']==[126.0,132.0,23.0] and r['triangles']>5000
assert not out.exists(),'Review existing output before rerunning'
for r in entries:
 dst=out/r['file']; dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r['input'],dst)
 assert hashlib.sha256(dst.read_bytes()).hexdigest()==r['sha256']
(out/'文件来源与校验.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
text='''# 最新 STL — 2026-11-13

主板盒更新为总厚 48 mm、实体 M3 打印内螺纹。其余结构沿用侧下电控舱、灯架左置、80×80 mm 摄像头板占位版本。

- 01_结构件：11 个结构件；本轮需要重打框架和带四柱的后盖。
- 02_参考占位_不用于加工：8 个参考模型。
- 03_先打印螺纹试件：1 个双端螺纹试件。

## 本轮变化

| 项目 | 原尺寸 | 当前尺寸 |
|---|---|---|
| PCB 支撑柱高度（不含后盖） | 22 mm | 20 mm |
| 框架深度 | 47 mm | 42 mm |
| 前后盖厚度 | 各 3 mm | 各 3 mm |
| 盒体总厚度 | 53 mm | 48 mm |

框架四角柱前后两端各设 8 mm 螺纹，共 8 段；后盖四柱顶端各设 8 mm 螺纹，共 4 段。采用 M3×0.5 右旋实体牙形，起始孔 Ø2.6 mm，带打印配合余量。螺纹不是装饰线，已包含在 STL 网格中。前后盖仍为 Ø3.4 mm 通孔；安装耳仍为 Ø4.5 mm 通孔，继续用 M4。

前盖孔位、窗口和六条横槽保持原形，已有前盖可复用。本包的前盖原生坐标随减薄调整，单件打印形状不变。

根据当前包络，背面插头距后盖内面约 2 mm，U5 距前盖内面约 2.4 mm；开关位于原窗口内。包络未完全按实物测量，故本次不进一步压缩。减薄后已检查当前姿态实体干涉及装配配合，未完成全行程、真实线束和强度验证。

## 打印与装配

先打印双端试件，用实际 M3 螺钉检查两端能否正常旋入与锁紧。牙形能打印不等于已验证你的机器、材料和螺钉的配合；若试件过紧或过松，应先调整补偿，再打印整盒。

盖板使用短螺钉分别从两端拧入框架柱，不需要外加螺母。M3×8 穿过 3 mm 盖板后，未加垫片时进入约 5 mm；PCB 螺钉应按实物板厚、垫片和有效螺纹深度选择，避免顶底。

单位为 mm；二进制 STL，SolidWorks 精细质量。源实体有效性、螺纹特征参数、STL 长度/有限坐标/尺寸及复制哈希已核对；网格邻接校验按 0.0001 mm 合并近重合坐标，仅用于检查，不修改网格。

本包包含 20 个 STL（含试件），旧版本保留。对应装配与详细记录在 主板盒_M3打印螺纹_减薄48mm_20261112 目录，该任务于 11 月 12 日开始、11 月 13 日完成。

## 文件清单

| 文件 | XYZ 尺寸 mm | 三角面数 |
|---|---|---|
'''
for r in entries:text+='|'+r['file']+'|'+' × '.join(f'{x:g}' for x in r['size_mm'])+'|'+str(r['triangles'])+'|\n'
(out/'先看这里.md').write_text(text,encoding='utf-8')
zpath=b/'最新STL_20261113.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for p in out.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(b))
with zipfile.ZipFile(zpath) as z:assert z.testzip() is None
print(json.dumps({'count':len(entries),'updated':[r for r in entries if str(w) in r['input']]},ensure_ascii=False))
