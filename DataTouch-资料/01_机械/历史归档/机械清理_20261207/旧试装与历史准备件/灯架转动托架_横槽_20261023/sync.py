from pathlib import Path
import struct,math,shutil,csv,hashlib
p=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型\灯架转动托架_横槽_20261023')
dest=p.parent/'新建零件_STL_20261021'; origin=p.parent/'补光灯支架试装_20261021'
f=p/'补光灯_转动托架.STL'; data=f.read_bytes(); n=struct.unpack_from('<I',data,80)[0]
assert len(data)==84+50*n
lo=[math.inf]*3;hi=[-math.inf]*3
for rec in struct.iter_unpack('<12fH',data[84:]):
 for i in range(3,12,3):
  for k in range(3):lo[k]=min(lo[k],rec[i+k]);hi[k]=max(hi[k],rec[i+k])
size=[hi[k]-lo[k] for k in range(3)];assert all(abs(a-b)<.001 for a,b in zip(size,[37,11,36])),size
backup=dest/'历史备份_20261023_转动托架双圆孔';backup.mkdir(exist_ok=True)
for q in [dest/f.name,dest/'导出清单.csv']:
 if not(backup/q.name).exists():shutil.copy2(q,backup/q.name)
shutil.copy2(f,dest/f.name)
assert hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256((dest/f.name).read_bytes()).digest()
rows=list(csv.DictReader((dest/'导出清单.csv').open(encoding='utf-8-sig',newline='')))
for r in rows:
 if r['文件'].casefold()==f.name.casefold():
  r.update({'三角面数':str(n),'X尺寸mm':f'{size[0]:.4f}','Y尺寸mm':f'{size[1]:.4f}','Z尺寸mm':f'{size[2]:.4f}','源文件':str(origin/'补光灯_转动托架.SLDPRT')})
with (dest/'导出清单.csv').open('w',encoding='utf-8-sig',newline='') as o:
 w=csv.DictWriter(o,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
old=origin/'补光灯_转动托架.step'
if not(p/'修改前_双圆孔.step').exists():shutil.copy2(old,p/'修改前_双圆孔.step')
shutil.copy2(p/'补光灯_转动托架_横槽22p4x3p4.step',old)
note='灯架转动托架已于2026-10-23更新：原两个Ø3.4、孔距19 mm圆孔连通为22.4×3.4 mm两端圆弧槽，贯穿3 mm厚托板。零件外形37×11×36 mm保持不变。SLDPRT、STEP与集中目录同名STL已同步。原双圆孔版本已备份。实体有效、切除体积与理论值166.562391693 mm³一致；当前闭盖和开盖整机配合无报错。此修改保持原装配定位，不新增横向滑动配合。'
(p/'修改说明.md').write_text(note,encoding='utf-8-sig')
with (dest/'同步说明_20261023.md').open('a',encoding='utf-8-sig') as o:o.write('\n\n'+note+'\n')
print('STL triangles=',n,'dimensions mm=',size,'SYNC_OK')
