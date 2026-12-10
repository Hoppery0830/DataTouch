from pathlib import Path
import json,shutil,zipfile,struct,hashlib
from collections import Counter
from PIL import Image
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型')
w=b/'主板盒前盖_左下开口_竖槽_20261114'
p=w/'STL'/'主板盒_前盖_左下开口_六竖槽.STL'
data=p.read_bytes(); n=struct.unpack_from('<I',data,80)[0]
assert len(data)==84+50*n
verts=[];edges=Counter();volume=0
for i in range(n):
 a=struct.unpack_from('<12fH',data,84+i*50)
 vv=[tuple(round(x,4) for x in a[j:j+3]) for j in (3,6,9)]
 verts.extend(vv)
 for x,y in ((vv[0],vv[1]),(vv[1],vv[2]),(vv[2],vv[0])):edges[tuple(sorted((x,y)))]+=1
 a,bv,c=vv
 volume+=(a[0]*(bv[1]*c[2]-bv[2]*c[1])+a[1]*(bv[2]*c[0]-bv[0]*c[2])+a[2]*(bv[0]*c[1]-bv[1]*c[0]))/6
assert all(v==2 for v in edges.values())
size=[round(max(v[i] for v in verts)-min(v[i] for v in verts),3) for i in range(3)]
assert size==[126,132,3],size
# All openings are through cuts; volume must agree with design within tessellated circle tolerance.
import math
expected=(126*132-21*27-6*3*48-4*math.pi*1.7**2)*3
assert abs(abs(volume)-expected)<1,(volume,expected)
Image.open(w/'前盖正视图.bmp').save(w/'前盖正视图.png')
old=b/'最新STL_20261113'; out=b/'最新STL_20261114'
assert not out.exists()
shutil.copytree(old,out)
rows=json.loads((out/'文件来源与校验.json').read_text(encoding='utf-8'))
for r in rows:
 if '主板盒_前盖_48mm版_通孔' in r['file']:
  stale=out/r['file'];assert stale.parent==out/'01_结构件';stale.unlink()
  r.update(file='01_结构件/'+p.name,input=str(p),source=str(w/(p.stem+'.SLDPRT')),triangles=n,size_mm=size,adjacency_flags=0,sha256=hashlib.sha256(data).hexdigest())
  shutil.copy2(p,out/r['file'])
(out/'文件来源与校验.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
readme='''# 最新 STL — 2026-11-14

本次只修改前盖：正面朝向下，21×27 mm 开口移到左下方（左下角距板左边 12 mm、底边 28 mm）；六条通风槽改为 3×48 mm 竖槽，中心间距 8 mm，位于上半部。外形 126×132×3 mm，四角 Ø3.4 mm 通孔不变。

需要重新打印前盖。其余 19 个 STL 与 11 月 13 日版相同，包括 M3 螺纹试件。

注意：本次更新前盖单件，未移动 PCB 或旧装配中的开关占位。旧装配开关占位位于原开口处，不能据此声称新开口与实物开关对齐；整机装配仍为 11 月 13 日版本。

已检查前盖原生实体、特征重建、STL 封闭性、外形尺寸及切除体积。

框架深度 42 mm，后盖四柱 20 mm，含前后盖总厚 48 mm；前后盖通孔、安装耳 M4，框架和 PCB 支柱为 M3×0.5 实体螺纹。先打印试件确认实际螺钉配合。
'''
(out/'先看这里.md').write_text(readme,encoding='utf-8')
(w/'修改说明.md').write_text(readme,encoding='utf-8')
zpath=b/'最新STL_20261114.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for f in out.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(b))
with zipfile.ZipFile(zpath) as z:assert z.testzip() is None
print('PASS',n,size,'volume',abs(volume),'STL_COUNT',len(list(out.rglob('*.STL'))))
