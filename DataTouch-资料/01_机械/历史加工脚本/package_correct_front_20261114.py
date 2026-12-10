from pathlib import Path
import json,shutil,struct,zipfile,hashlib,math
from collections import Counter
from PIL import Image
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型');w=b/'主板盒前盖_开关对位修正版_20261114';old=b/'最新STL_20261113';out=b/'最新STL_20261114_开关对位修正版'
log=(w/'生成与检查日志.txt').read_text(encoding='utf-8-sig'); assert 'ALIGNED_FRONT_DONE' in log and 'collisions=0 failed=0' in log and 'CHECK_FINISHED' in log
p=w/'STL'/'主板盒_前盖_开关对位_六竖槽.STL';data=p.read_bytes();n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+n*50
edges=Counter();verts=[];vol=0
for i in range(n):
 a=struct.unpack_from('<12fH',data,84+50*i);vs=[tuple(round(x,4) for x in a[j:j+3]) for j in (3,6,9)];verts.extend(vs)
 for x,y in ((vs[0],vs[1]),(vs[1],vs[2]),(vs[2],vs[0])):edges[tuple(sorted((x,y)))]+=1
 a,c,d=vs;vol+=(a[0]*(c[1]*d[2]-c[2]*d[1])+a[1]*(c[2]*d[0]-c[0]*d[2])+a[2]*(c[0]*d[1]-c[1]*d[0]))/6
assert all(v==2 for v in edges.values());size=[round(max(v[i] for v in verts)-min(v[i] for v in verts),3) for i in range(3)];assert size==[126,132,3]
assert abs(abs(vol)-(126*132-21*27-6*3*48-4*math.pi*1.7**2)*3)<1
assert not out.exists();rows=json.loads((old/'文件来源与校验.json').read_text(encoding='utf-8'))
for r in rows:
 src=old/r['file']
 if '主板盒_前盖_' in r['file']:
  src=p;r.update(file='01_结构件/'+p.name,input=str(p),source=str(w/(p.stem+'.SLDPRT')),triangles=n,size_mm=size,adjacency_flags=0,sha256=hashlib.sha256(data).hexdigest())
 dest=out/r['file'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest);assert hashlib.sha256(dest.read_bytes()).hexdigest()==r['sha256']
(out/'文件来源与校验.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
note='''# 2026-11-14 开关对位修正版

使用此包替代此前的“左下开口”版。前盖开口依据当前整机中的开关占位，经过组件坐标转换后定位；PCB 安装方向未改变。

按前盖正视图：开关在右上方。21×27 mm 开口中心 (103.5, 90) mm，左下角 (93, 76.5) mm。当前开关模型投影为 X=96~111、Y=80~100 mm，四周余量为左右各 3 mm、上下各 3.5 mm。该开关仍为待实物校核的包络模型，尚不能替代实物测量。

六条 3×48 mm 竖槽排列在下半部，间距 8 mm。前盖外形 126×132×3 mm，四角 Ø3.4 通孔不变。仅需重打前盖，其余 19 个 STL 与 11 月 13 日版相同。主板及电路未改。

整机已替换修正版前盖并检查当前姿态实体干涉；检查结果以随附源目录日志为准。前盖实体、STL 封闭性、尺寸、切除体积检查通过。

本包共 20 个 STL，包含 11 个结构件、8 个参考模型、1 个螺纹试件。
'''
(out/'先看这里.md').write_text(note,encoding='utf-8');(w/'修改说明.md').write_text(note,encoding='utf-8')
Image.open(w/'前盖正视图.bmp').save(w/'前盖正视图.png')
zpath=b/'最新STL_20261114_开关对位修正版.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for f in out.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(b))
with zipfile.ZipFile(zpath) as z:assert z.testzip() is None
for target in [b/'最新STL_20261114',b/'主板盒前盖_左下开口_竖槽_20261114']:
 (target/'已停用_开口未对准开关.txt').write_text('此版开口未对准开关，请使用 最新STL_20261114_开关对位修正版。旧文件仅供追溯，不用于打印。',encoding='utf-8')
print('VERIFIED',len(rows),'files; volume',abs(vol))
