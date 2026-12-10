from pathlib import Path
from collections import Counter
import struct,json,math,hashlib,shutil,zipfile
from pypdf import PdfReader
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型');w=b/'交付准备_20261116';out=b/'DataTouch_整机交付_SW2024_20261116';v=out/'05_校验记录';v.mkdir(exist_ok=True)
log=(w/'交付包重开验证.txt').read_text(encoding='utf-8-sig');assert 'PACKAGE_OPEN_VERIFIED components=35 unique=31' in log and 'ALL_DISK_FILES_REMAIN_2024' in log
original=json.loads((w/'current_components.json').read_text(encoding='utf-8-sig'))
opened=json.loads((w/'packaged_open_audit.json').read_text(encoding='utf-8-sig'))
bom=json.loads((out/'04_说明与清单/整机零件清单.json').read_text(encoding='utf-8'))
for item in bom:
 left=[tuple(round(t,10) for t in r['transform']) for r in original if Path(r['source']).stem==item['零件或总成']]
 right=[tuple(round(t,10) for t in r['transform']) for r in opened if r['file']==item['SW2024文件']]
 if item['零件或总成'] in ['补光灯_转动托架','补光灯板_外形占位_厚度暂定']:
  assert len(left)==len(right)==1
  assert all(abs(left[0][k]-right[0][k])<1e-9 for k in range(9,16))
  angle=math.degrees(math.acos(max(-1,min(1,right[0][4]))));assert 0<=angle<=60.000001
 else:assert sorted(left)==sorted(right),(item['零件或总成'],'transform mismatch')
assert len(list((out/'01_SW2024原生模型').glob('*.SLDPRT')))==30
assert len(list((out/'01_SW2024原生模型').glob('*.SLDASM')))==2
stls=list((out/'03_STL打印与占位').rglob('*.STL'));assert len(stls)==20
results=[]
for p in stls:
 data=p.read_bytes();n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+50*n,(p,n)
 lo=[math.inf]*3;hi=[-math.inf]*3;edges=Counter()
 for i in range(n):
  a=struct.unpack_from('<12fH',data,84+i*50);vs=[tuple(a[j:j+3]) for j in (3,6,9)]
  for xyz in vs:
   assert all(math.isfinite(t) for t in xyz)
   for k in range(3):lo[k]=min(lo[k],xyz[k]);hi[k]=max(hi[k],xyz[k])
  vs=[tuple(round(t,4) for t in xyz) for xyz in vs]
  if len(set(vs))==3:
   for x,y in ((vs[0],vs[1]),(vs[1],vs[2]),(vs[2],vs[0])):edges[tuple(sorted((x,y)))]+=1
 bad=sum(x!=2 for x in edges.values());assert bad==0,(p,bad)
 results.append({'file':str(p.relative_to(out)),'triangles':n,'size_mm':[round(hi[k]-lo[k],4) for k in range(3)],'nonmanifold_edges_at_0.0001mm':bad,'sha256':hashlib.sha256(data).hexdigest()})
steps=list((out/'02_STEP通用格式').rglob('*.step'));assert len(steps)==32,len(steps)
step_report=[]
for p in steps:
 data=p.read_bytes();assert b'ISO-10303-21;' in data[:200] and b'END-ISO-10303-21;' in data[-200:],p
 step_report.append({'file':str(p.relative_to(out)),'bytes':len(data),'closed_shell_records':data.count(b'CLOSED_SHELL'),'solid_records':data.count(b'MANIFOLD_SOLID_BREP'),'sha256':hashlib.sha256(data).hexdigest()})
pdf=out/'04_说明与清单/DataTouch_当前整机结构与组装说明.pdf';reader=PdfReader(pdf);assert len(reader.pages)==6
for p in reader.pages:assert len(p.extract_text())>400
(v/'STL校验.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
(v/'STEP文件校验.json').write_text(json.dumps(step_report,ensure_ascii=False,indent=2),encoding='utf-8')
for name in ['native2024_audit.json','packaged_open_audit.json','current_components.json','交付包重开验证.txt','副本外部依赖状态校验.txt']:
 shutil.copy2(w/name,v/name)
summary='''DataTouch 交付验证记录
模型快照：2026-11-16 当前整机
整理完成：2026-11-17

原生文件：30 SLDPRT + 2 SLDASM，全部最终版本 17000（SolidWorks 2024）。
关联导入源：2 个 STEP/STP，已放在模型同目录。
在 SolidWorks 2025 中只读重新打开交付装配：35 个组件实例、31 种被引用文档全部解析到交付目录；实体有效性检查通过，磁盘文件仍保持 2024。
转换后的固定组件变换与原始当前装配逐一比较一致（坐标变换分量取 10 位小数）。只读重建检查通过。
两件可调灯架组件（转动托架与灯板）在重建中由采集时约 50.2° 转到 60°限位；转轴位置不变，0–60°调节配合保留。该自由度变化不作为固定零件变换一致性判定。
此项重开检查使用 SW2025，不是队友机器上的 SW2024 启动测试。

yaw 电机支架交付副本已断开旧外部装配更新关联；所有外部引用状态为 Broken(0)，处理前后实体体积相同。历史路径仍可能出现在引用记录中，不再作为活动更新依赖。
STEP：整机 1 + 单件/子装配 31，32 个文件的 ISO 文件头尾校验通过。
STL：20 个，有限坐标、二进制长度、尺寸及按 0.0001 mm 合并近重合点的边邻接检查通过，未修改网格。
PDF：6 页，已逐页渲染并人工检查，无裁切和溢出。

当前模型有部分购件/板卡/插头占位。未在本次交付中新增强度、全行程运动或真实线束验证。旧倒装静态干涉记录详见说明。
'''
(v/'校验结论.txt').write_text(summary,encoding='utf-8-sig')
readme=out/'先读我.txt';text=readme.read_text(encoding='utf-8-sig');text=text.replace('DataTouch 整机交付 2026-11-16','DataTouch 整机交付\n模型快照 2026-11-16，整理完成 2026-11-17');readme.write_text(text,encoding='utf-8-sig')
manifest=[]
for p in sorted(out.rglob('*')):
 if p.is_file() and p.name!='文件校验_SHA256.json':manifest.append({'file':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(v/'文件校验_SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
archive=b/'DataTouch_整机交付_SW2024_20261117.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in out.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(b))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(manifest)+1
 for r in manifest:
  assert hashlib.sha256(z.read(out.name+'/'+r['file'])).hexdigest()==r['sha256']
print('PACKAGE_COMPLETE',archive.stat().st_size,'bytes',len(manifest)+1,'files')
