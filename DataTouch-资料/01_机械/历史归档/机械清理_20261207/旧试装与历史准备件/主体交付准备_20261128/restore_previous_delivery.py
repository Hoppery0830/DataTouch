"""Restore only the prior delivery files rewritten by this session's SW conversion."""
from pathlib import Path
import csv
import hashlib
import json
import zipfile

base = Path(__file__).resolve().parent.parent
old = base / 'DataTouch_整机交付_SW2024_20261116'
new = base / 'DataTouch_主体设备_SW2024_20261128'
with (new / '主体设备零件清单.csv').open(encoding='utf-8-sig', newline='') as f:
    allowed = {r['SW2024文件'] for r in csv.DictReader(f)}
manifest = json.loads((old / '05_校验记录/文件校验_SHA256.json').read_text(encoding='utf-8'))
def sha(data):
    return hashlib.sha256(data).hexdigest()
with zipfile.ZipFile(base / 'DataTouch_整机交付_SW2024_20261117.zip') as delivered:
    restored = 0
    for row in manifest:
        p = old / row['file']
        if sha(p.read_bytes()) == row['sha256']:
            continue
        assert p.parent.name == '01_SW2024原生模型' and p.name in allowed, p
        data = delivered.read(old.name + '/' + row['file'])
        assert sha(data) == row['sha256'], p
        p.write_bytes(data)
        restored += 1
    assert all(sha((old / r['file']).read_bytes()) == r['sha256'] for r in manifest)
print('PREVIOUS_DELIVERY_RESTORED', restored)
