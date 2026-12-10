from pathlib import Path
import json,shutil,struct,zipfile,hashlib,math
from collections import Counter
from PIL import Image
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型');w=b/'主板倒装_左下开关窗_20261114';old=b/'最新STL_20261113';out=b/'最新STL_20261114_主板倒装版'
log=(w/'生成与检查日志.txt').read_text(encoding='utf-8-sig'); assert 'INVERTED_FRONT_DONE' in log and 'collisions=0 failed=0' in log and 'CHECK_FINISHED' in log
p=w/'STL'/'主板盒_前盖_倒装左下开关窗_六竖槽.STL';data=p.read_bytes();n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+n*50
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
note='''# 2026-11-14 主板倒装版（最终采用）

主板在板面内旋转 180° 倒装，元件面朝向前盖不变。装配中的 PCB、U1/U5 模块包络、接口和插头包络已同步旋转。四个安装孔旋转后仍与原四柱同轴，因此框架和后盖无须重打。

前盖左下开关窗：21×27 mm，中心距左边 22.5 mm、底边 42 mm；窗口左下角距左边 12 mm、底边 28.5 mm。倒装开关包络投影 X=15~30、Y=32~52 mm；开口左右各余 3 mm、上下各余 3.5 mm。

上半部六条 3×48 mm 竖槽，中心间距 8 mm；第一槽左下角 (50.5,64.5) mm。盖板外形 126×132×3 mm，四角 Ø3.4 mm 通孔不变。

仅需重打本版前盖。框架深度 42 mm、后盖柱高 20 mm、盒体总厚 48 mm；M3 实体螺纹及 M4 安装耳保留。

已检查倒装后的安装孔对位、当前装配姿态实体干涉、前盖 STL 封闭性/尺寸/切除体积。模块高度及插头包络的厚度方向未变，名义间隙仍为背面插头 2 mm、U5 前方 2.4 mm。实际插头、线束转弯空间和开关尺寸仍需实物确认；开关模型为现有占位包络。

本包共 20 个 STL：11 个结构件、8 个参考占位、1 个螺纹试件。除前盖外，单件几何与 11 月 13 日版一致；PCB 倒装通过整机装配变换表达，不改 PCB 电路。

此前“左下开口版”未同步倒装且窗口纵向偏 0.5 mm；“开关对位修正版”为正装方向，均不作为本次最终打印版本。
'''
(out/'先看这里.md').write_text(note,encoding='utf-8');(w/'修改说明.md').write_text(note,encoding='utf-8')
Image.open(w/'前盖正视图.bmp').save(w/'前盖正视图.png')
zpath=b/'最新STL_20261114_主板倒装版.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for f in out.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(b))
with zipfile.ZipFile(zpath) as z:assert z.testzip() is None
for target in [b/'最新STL_20261114',b/'最新STL_20261114_开关对位修正版',b/'主板盒前盖_左下开口_竖槽_20261114',b/'主板盒前盖_开关对位修正版_20261114']:
 (target/'版本已替代_请用主板倒装版.txt').write_text('用户确定主板倒装，请使用 最新STL_20261114_主板倒装版。此目录保留用于追溯。',encoding='utf-8')
print('VERIFIED',len(rows),'files; volume',abs(vol))
