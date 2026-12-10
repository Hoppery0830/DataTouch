from pathlib import Path
import struct, math, shutil, csv, hashlib
from datetime import datetime
src=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型\电控盒与电源托座_20261022')
dest=src.parent/'新建零件_STL_20261021'
assert 'STL_EXPORT_FINISHED' in (src/'stl_export_log.txt').read_text(encoding='utf-8-sig')
paths=[Path(p) for p in (src/'新建零件清单.txt').read_text(encoding='utf-8-sig').splitlines() if p.strip()]
alias={'底板_新增四个电控固定沉孔':'底板_300x300x8_安装孔槽及理线孔','滑台支架_新增四个M3直连通孔':'30mm底座_M4连接孔'}
mechanical=set(alias)|{'主板盒_竖式框架_126x132x53','主板盒_后盖与四柱','主板盒_前盖_开关窗与通风','JSL电源托座_160x40_底部穿带'}
expected={'底板_新增四个电控固定沉孔':(300,300,8),'滑台支架_新增四个M3直连通孔':(185,237,50),'主板盒_竖式框架_126x132x53':(154,132,47),'主板盒_后盖与四柱':(126,132,25),'主板盒_前盖_开关窗与通风':(126,132,3),'JSL电源托座_160x40_底部穿带':(160,40,9)}
def inspect(f):
    data=f.read_bytes(); n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*n and n>0, f'Invalid binary STL: {f}'
    low=[float('inf')]*3; high=[-float('inf')]*3
    for rec in struct.iter_unpack('<12fH',data[84:]):
        for i in range(3,12,3):
            for k in range(3):
                v=rec[i+k]; assert math.isfinite(v)
                low[k]=min(low[k],v); high[k]=max(high[k],v)
    return n,tuple(high[k]-low[k] for k in range(3))
plan=[]
for p in paths:
    f=src/'STL'/(p.stem+'.STL'); n,size=inspect(f)
    if p.stem in expected: assert all(abs(a-b)<0.02 for a,b in zip(size,expected[p.stem])), (p.stem,size)
    relative=Path(alias.get(p.stem,p.stem)+'.STL') if p.stem in mechanical else Path('参考占位_非加工件')/(p.stem+'.STL')
    plan.append((p,f,dest/relative,n,size))
backup=dest/('历史备份_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
backup.mkdir()
manifest=dest/'导出清单.csv'
rows=list(csv.DictReader(manifest.open(encoding='utf-8-sig',newline='')))
for f in [manifest,dest/'说明.md']:
    if f.exists(): shutil.copy2(f,backup/f.name)
for p,f,out,n,size in plan:
    if out.exists():
        rel=out.relative_to(dest); (backup/rel).parent.mkdir(parents=True,exist_ok=True); shutil.copy2(out,backup/rel)
    out.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(f,out)
    assert hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256(out.read_bytes()).digest()
    rel=out.relative_to(dest).as_posix()
    rows=[r for r in rows if r['文件'].casefold()!=rel.casefold()]
    rows.append(dict(zip(['文件','三角面数','X尺寸mm','Y尺寸mm','Z尺寸mm','源文件'],[rel,n,*[f'{v:.4f}' for v in size],str(p)])))
    print(f'{rel}: {n} triangles, {size} mm')
with manifest.open('w',encoding='utf-8-sig',newline='') as fp:
    writer=csv.DictWriter(fp,fieldnames=['文件','三角面数','X尺寸mm','Y尺寸mm','Z尺寸mm','源文件']);writer.writeheader();writer.writerows(rows)
note='''# STL 同步更新（2026-10-23）

STL均为毫米尺寸的二进制格式，使用SolidWorks精细质量从最新SLDPRT重新导出。已核对文件结构、主要零件尺寸及复制后的SHA-256。

根目录的底板_300x300x8_安装孔槽及理线孔.STL与30mm底座_M4连接孔.STL已替换为当前装配所用的最新底板、滑台支架实体，保持旧文件名方便继续使用。具体源文件见导出清单.csv。

本次包含红圈四角50×20孔组、原孔保留、支架1 mm孔位补偿、后盖双走线窗及前盖第六条横槽。根目录新增主板盒框架、前盖、后盖及电源托座STL。其他原有机械STL保持不变。

PCB、模块、接插件、电源外形和绑带示意模型放入“参考占位_非加工件”，仅用于布局参考。

替换前文件和旧清单已存入本目录“历史备份_...”子目录。当前机械模型仍为装配评审版，紧固件配套要求沿用“红圈四孔与第六横槽说明.md”。
'''
(dest/'同步说明_20261023.md').write_text(note,encoding='utf-8-sig')
old=(dest/'说明.md').read_text(encoding='utf-8-sig')
if '同步说明_20261023.md' not in old:
    (dest/'说明.md').write_text('最新同步：2026-10-23，详见 [同步说明](同步说明_20261023.md)。底板、支架同名STL已更新。\n\n'+old,encoding='utf-8-sig')
print('SYNC_COMPLETE',len(plan),'files; backup=',backup)
