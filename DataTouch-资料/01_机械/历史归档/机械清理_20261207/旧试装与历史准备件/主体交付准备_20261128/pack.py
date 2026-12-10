from collections import defaultdict
from pathlib import Path
import csv
import hashlib
import json
import zipfile

work = Path(__file__).resolve().parent
base = work.parent
package = base / 'DataTouch_主体设备_SW2024_20261128'
full = base / 'DataTouch_整机交付_SW2024_20261116'
model = package / '01_SW2024模型'
all_steps = list((package / '02_单件STEP').glob('*.step'))
all_steps.append(package / 'DataTouch_主体设备_AP214.step')
assert len(all_steps) == 16
for file in all_steps:
    data = file.read_bytes()
    assert b'ISO-10303-21;' in data[:200] and b'END-ISO-10303-21;' in data[-200:], file

log = (work / 'verify.log').read_text(encoding='utf-8-sig')
assert 'REOPEN_OK top=10 total=18 unique=15' in log and 'VERIFY_DONE' in log
prior = full / '05_校验记录/packaged_open_audit.json'
def transforms(path):
    result = defaultdict(list)
    for row in json.loads(path.read_text(encoding='utf-8-sig')):
        result[row['file']].append(tuple(round(v, 9) for v in row['transform']))
    return result
before = transforms(prior)
after = transforms(work / 'open_audit.json')
for file, placements in after.items():
    assert sorted(placements) == sorted(before[file]), ('Assembly position changed', file)

with (package / '主体设备零件清单.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
assert set(after) == {r['SW2024文件'] for r in rows}
assert all(len(after[r['SW2024文件']]) == int(r['数量']) for r in rows)
allowed = {'DataTouch_主体设备_SW2024.SLDASM', 'ZDT28-50行程.stp', 'ZDT_X42_L23Motor.STEP'} | set(after)
assert {f.name for f in model.iterdir() if not f.name.startswith('~$')} == allowed

(package / '先读我.txt').write_text(
    'DataTouch 主体设备交付包\n'
    '2026-11-28 | SolidWorks 2024\n\n'
    '将整个压缩包解压后，在 01_SW2024模型 中打开 DataTouch_主体设备_SW2024.SLDASM。'
    '保留同目录全部零件、传感器子装配和两个关联 STEP 文件。\n\n'
    '主体包括水平和竖直滑台、滑台支架、触摸端连接件、yaw 电机及其支架和转接件、'
    'HKVL-36 六轴力传感器总成。底板、龙门架、主板盒、外置电源、摄像头和补光灯属于整机外围。\n'
    '主体外形包络约为长 192 × 宽 55 × 高 269 mm，以原装配保存姿态为准。'
    '运动所需空间需按行程另算。\n\n'
    '01_SW2024模型 内有 1 个主体装配、1 个传感器子装配、14 个原生零件及 2 个关联 STEP 源文件。\n'
    '主体设备零件清单.csv 记录每种零件和总成的实例数量及文件名。'
    '传感器内部件随子装配提供，采购时按传感器总成计。\n'
    'DataTouch_主体设备_AP214.step 为主体总成的通用几何模型。'
    '02_单件STEP 内对应各零件和传感器子装配，便于单独查看。\n\n'
    '原生文件版本核验为 SW2024。使用本机 SW2025 只读打开并重建，主体及子装配引用均解析到交付目录。'
    '主体组件安装位置与源装配一致。接收方 SW2024 实际环境待打开确认。\n',
    encoding='utf-8-sig',
)

archive = base / (package.name + '.zip')
files = [p for p in sorted(package.rglob('*')) if p.is_file() and not p.name.startswith('~$')]
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for file in files:
        z.write(file, file.relative_to(base))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and len(z.namelist()) == len(files)
    for file in files:
        assert hashlib.sha256(z.read(file.relative_to(base).as_posix())).digest() == hashlib.sha256(file.read_bytes()).digest()
print('PACKAGE_OK', len(files), archive.stat().st_size)
