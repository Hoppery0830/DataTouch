from pathlib import Path
import json
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型');w=b/'交付准备_20261116'
c=json.loads((w/'current_components.json').read_text(encoding='utf-8-sig'))
(w/'step_sources.txt').write_text('\n'.join(sorted({r['source'] for r in c if r['loaded']})),encoding='utf-8-sig')
r=json.loads((b/'最新STL_20261114_主板倒装版/文件来源与校验.json').read_text(encoding='utf-8'))
(w/'stl_sources.tsv').write_text('\n'.join(x['source']+'\t'+x['file'] for x in r),encoding='utf-8-sig')
ps=f'''$ErrorActionPreference='Stop'
Add-Type -Path 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
Add-Type -Path '{w/'ExportDeliver.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll','System.Web.Extensions'
[ExportDeliver]::Run('{w}','{b/'DataTouch_整机交付_SW2024_20261116'}')
'''
(w/'exportdeliver.ps1').write_text(ps,encoding='utf-8-sig')
