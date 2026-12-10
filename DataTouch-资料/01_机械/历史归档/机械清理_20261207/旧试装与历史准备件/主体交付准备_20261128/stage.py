from pathlib import Path
import csv
import shutil

base = Path(__file__).resolve().parent.parent
source = base / 'DataTouch_整机交付_SW2024_20261116'
package = base / 'DataTouch_主体设备_SW2024_20261128'
model = package / '01_SW2024模型'
steps = package / '02_单件STEP'
steps.mkdir(exist_ok=True)
main_names = {
    '滑台支架_新增四个M3直连通孔', 'ZTD滑台', '方块', '手指支架1',
    'yaw电机支架', 'yaw电机法兰轴_重绘',
    'yaw电机圆盘_传感器六孔适配_20261014', 'ZDT_X42_L23Motor.STEP',
}
with (source / '04_说明与清单/整机零件清单.csv').open(encoding='utf-8-sig', newline='') as f:
    selected = [
        row for row in csv.DictReader(f)
        if row['零件或总成'] in main_names or 'HKVL-36  传感器装配体1-' in row['实例']
    ]
assert len(selected) == 15, [r['零件或总成'] for r in selected]
for row in selected:
    filename = row['SW2024文件']
    shutil.copy2(source / '01_SW2024原生模型' / filename, model / filename)
    filename = row['STEP文件']
    shutil.copy2(source / '02_STEP通用格式/单件' / filename, steps / filename)
for filename in ('ZDT28-50行程.stp', 'ZDT_X42_L23Motor.STEP'):
    shutil.copy2(source / '01_SW2024原生模型' / filename, model / filename)
fields = ['零件或总成', '数量', '类别', '用途', 'SW2024文件', 'STEP文件']
with (package / '主体设备零件清单.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(selected)
