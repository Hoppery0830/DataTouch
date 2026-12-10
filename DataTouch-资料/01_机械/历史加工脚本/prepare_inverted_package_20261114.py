from pathlib import Path
p=Path(r'D:\Develop\ESP32CODE\DataTouch\docs')
s=(p/'package_correct_front_20261114.py').read_text(encoding='utf-8')
s=s.replace("w=b/'主板盒前盖_开关对位修正版_20261114'","w=b/'主板倒装_左下开关窗_20261114'")
s=s.replace('最新STL_20261114_开关对位修正版','最新STL_20261114_主板倒装版').replace('ALIGNED_FRONT_DONE','INVERTED_FRONT_DONE').replace('主板盒_前盖_开关对位_六竖槽','主板盒_前盖_倒装左下开关窗_六竖槽')
start=s.index("note='''");end=s.index("'''",start+8)+3
s=s[:start]+'''note='''+"'''"+'''# 2026-11-14 主板倒装版（最终采用）

主板在板面内旋转 180° 倒装，元件面朝向前盖不变。装配中的 PCB、U1/U5 模块包络、接口和插头包络已同步旋转。四个安装孔旋转后仍与原四柱同轴，因此框架和后盖无须重打。

前盖左下开关窗：21×27 mm，中心距左边 22.5 mm、底边 42 mm；窗口左下角距左边 12 mm、底边 28.5 mm。倒装开关包络投影 X=15~30、Y=32~52 mm；开口左右各余 3 mm、上下各余 3.5 mm。

上半部六条 3×48 mm 竖槽，中心间距 8 mm；第一槽左下角 (50.5,64.5) mm。盖板外形 126×132×3 mm，四角 Ø3.4 mm 通孔不变。

仅需重打本版前盖。框架深度 42 mm、后盖柱高 20 mm、盒体总厚 48 mm；M3 实体螺纹及 M4 安装耳保留。

已检查倒装后的安装孔对位、当前装配姿态实体干涉、前盖 STL 封闭性/尺寸/切除体积。模块高度及插头包络的厚度方向未变，名义间隙仍为背面插头 2 mm、U5 前方 2.4 mm。实际插头、线束转弯空间和开关尺寸仍需实物确认；开关模型为现有占位包络。

本包共 20 个 STL：11 个结构件、8 个参考占位、1 个螺纹试件。除前盖外，单件几何与 11 月 13 日版一致；PCB 倒装通过整机装配变换表达，不改 PCB 电路。

此前“左下开口版”未同步倒装且窗口纵向偏 0.5 mm；“开关对位修正版”为正装方向，均不作为本次最终打印版本。
''' + "'''"+s[end:]
start=s.index('for target in [');end=s.index("print('VERIFIED'",start)
s=s[:start]+'''for target in [b/'最新STL_20261114',b/'最新STL_20261114_开关对位修正版',b/'主板盒前盖_左下开口_竖槽_20261114',b/'主板盒前盖_开关对位修正版_20261114']:
 (target/'版本已替代_请用主板倒装版.txt').write_text('用户确定主板倒装，请使用 最新STL_20261114_主板倒装版。此目录保留用于追溯。',encoding='utf-8')
'''+s[end:]
(p/'package_inverted_front_20261114.py').write_text(s,encoding='utf-8')
print('Prepared package script')
