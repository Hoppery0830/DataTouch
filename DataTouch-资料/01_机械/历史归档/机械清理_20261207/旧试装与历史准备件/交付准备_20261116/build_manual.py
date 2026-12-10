from pathlib import Path
from collections import Counter, defaultdict
import json,csv,shutil,html
from PIL import Image as PILImage
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4

b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型');w=b/'交付准备_20261116';out=b/'DataTouch_整机交付_SW2024_20261116';docs=out/'04_说明与清单';docs.mkdir(exist_ok=True)
assets=docs/'图片';assets.mkdir(exist_ok=True)
for src in [w/'整机含电源.png',w/'电控侧视图.png',b/'主板倒装_左下开关窗_20261114/前盖正视图.png']:
 shutil.copy2(src,assets/src.name)
rows=json.loads((w/'current_components.json').read_text(encoding='utf-8-sig'))
groups=defaultdict(list)
for row in rows:groups[row['source']].append(row)
native=list((out/'01_SW2024原生模型').glob('*'))
stlmeta=json.loads((b/'最新STL_20261114_主板倒装版/文件来源与校验.json').read_text(encoding='utf-8'))
stlmap={Path(r['source']).name:r['file'] for r in stlmeta}
brief={
'底板_215_侧舱及电源新孔':('结构件','整机基准及固定孔；215×215×8 mm'),
'龙门架_侧舱框_灯架左侧短槽':('结构件','承力骨架、侧舱框、摄像头及灯架安装'),
'滑台支架_新增四个M3直连通孔':('结构件','连接水平滑台与竖直滑台；保留原孔'),
'主板盒_框架42mm_M3打印螺纹':('结构件','竖式盒框及前后两端 M3 内螺纹'),
'主板盒_后盖_20mm四柱_M3打印螺纹':('结构件','后盖与 PCB 支柱一体'),
'主板盒_前盖_倒装左下开关窗_六竖槽':('结构件','左下开关窗，六条竖槽；倒装主板专用'),
'补光灯_固定吊耳_V2':('结构件','灯架与龙门架横梁的固定连接'),
'补光灯_转动托架':('结构件','灯板安装、角度调节及连通短槽'),
'电源托座_带内穿绑带槽':('结构件','电源定位、承托及绑带穿行'),
'yaw电机圆盘_传感器六孔适配_20261014':('结构件','yaw 轴与传感器的六孔转接圆盘'),
'yaw电机法兰轴_重绘':('结构件','电机轴至圆盘的连接件；加工配合须核实'),
'yaw电机支架':('既有结构件','固定 yaw 电机；交付副本已断开历史外部关联'),
'手指支架1':('既有结构件','触摸端支架；按模型与实物定位'),
'方块':('既有结构件','既有连接组件；名称沿用原文件，装配位置见整机'),
'ZTD滑台':('购件模型','水平及竖直滑台，同一零件使用 2 次'),
'ZDT_X42_L23Motor.STEP':('购件模型','yaw 电机外形；使用实际电机'),
'HKVL-36  传感器装配体1':('购件子装配','六轴力传感器总成；子零件仅用于表达总成'),
}
records=[]
for i,(source,instances) in enumerate(sorted(groups.items(),key=lambda p:Path(p[0]).stem),1):
 name=Path(source).stem
 if name in brief:category,desc=brief[name]
 elif any(k in name for k in ['占位','包络','示意']):category,desc='参考占位','仅用于空间检查，不作为实物制造依据'
 elif name.startswith('hexagon socket'):category,desc='标准件','传感器子装配内的 M3×8 螺钉；不代表全机紧固件总量'
 else:category,desc='购件内部零件','传感器总成内部件，不单独采购或打印'
 matches=[p for p in native if p.suffix.lower()==Path(source).suffix.lower() and p.stem.endswith(name+'_SW2024')]
 assert len(matches)==1,(name,matches)
 rec={'编号':f'P{i:02d}','零件或总成':name,'数量':len(instances),'类别':category,'用途':desc,'SW2024文件':matches[0].name,'STEP文件':name+'.step','STL文件':stlmap.get(Path(source).name,''),'当前显示状态':'隐藏' if all(r['hidden'] for r in instances) else '显示','实例':'; '.join(r['instance'] for r in instances)}
 records.append(rec)
with (docs/'整机零件清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=records[0].keys());writer.writeheader();writer.writerows(records)
(docs/'整机零件清单.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')

pdfmetrics.registerFont(TTFont('Song',r'C:\Windows\Fonts\simsun.ttc',subfontIndex=0))
pdfmetrics.registerFont(TTFont('Hei',r'C:\Windows\Fonts\simhei.ttf'))
styles={
'title':ParagraphStyle('title',fontName='Hei',fontSize=23,leading=31,spaceAfter=14,textColor=colors.HexColor('#172c3b')),
'h1':ParagraphStyle('h1',fontName='Hei',fontSize=17,leading=24,spaceAfter=12,textColor=colors.HexColor('#172c3b')),
'h2':ParagraphStyle('h2',fontName='Hei',fontSize=12,leading=18,spaceBefore=9,spaceAfter=5),
'body':ParagraphStyle('body',fontName='Song',fontSize=10.5,leading=16,spaceAfter=7,wordWrap='CJK'),
'small':ParagraphStyle('small',fontName='Song',fontSize=9,leading=13,spaceAfter=5,wordWrap='CJK',textColor=colors.HexColor('#455561')),
'cell':ParagraphStyle('cell',fontName='Song',fontSize=9,leading=13,wordWrap='CJK'),
'head':ParagraphStyle('head',fontName='Hei',fontSize=9,leading=13,textColor=colors.white,wordWrap='CJK')}
story=[];md=[]
def p(text,style='body'):
 story.append(Paragraph(html.escape(text),styles[style]));md.append(('## ' if style=='h1' else '### ' if style=='h2' else '# ' if style=='title' else '')+text+'\n')
def table(headers,data,widths):
 ts=[[Paragraph(html.escape(str(x)),styles['head']) for x in headers]]+[[Paragraph(html.escape(str(x)),styles['cell']) for x in row] for row in data]
 t=Table(ts,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#263f50')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d1d9dd')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f1f5f7')])]))
 story.append(t);story.append(Spacer(1,9));md.extend(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(map(str,r))+'|' for r in data]+[''])
def pic(name,width,height,caption):
 im=Image(str(assets/name));im._restrictSize(width,height);story.append(im);p(caption,'small');md.append('![示意图](图片/'+name+')\n')
def page():story.append(PageBreak());md.append('\n---\n')

p('DataTouch 整机结构与组装说明','title')
p('模型快照 2026-11-16  ·  整理完成 2026-11-17  ·  SW2024','small')
p('本包用于接手当前整机模型、识别零件并完成机械组装。当前采用 215×215 mm 底板、侧下电控舱、主板倒装、左下开关窗和六条竖槽。整机状态取自 11 月 16 日当前打开并保存的装配，不使用早期 300 mm 底板或主板正装版本。')
pic('整机含电源.png',470,318,'图 1 当前整机。为便于说明，预览和整机 STEP 已显示电源及托座；原生装配保留采集时的显示状态。')
p('收到文件后先做这三步','h2')
p('1. 将整个压缩包解压到本地短路径，例如 D:\\DataTouch_20261116；不要在压缩软件内直接打开装配。')
p('2. 在 01_SW2024原生模型 中打开“整机_主板倒装_左下开关窗.SLDASM”。全部同目录零件及两个外部 STEP 源文件须一起保留，暂勿单独改名或移动。')
p('3. 阅读本说明，再按“整机零件清单.csv”识别加工件、购件和参考占位。使用完整解析模式；如果电源未显示，在装配树中显示电源、托座与两条绑带。')
p('本包已通过 SW2025 的 2024 另存功能生成原生文件；全部 32 个 SLD 文件的最终版本记录为 2024。尚未在队友实际安装的 SW2024 中启动验证。另附 AP214 STEP 作为跨版本备用。','small')

page();p('1 结构模块和零件对应关系','h1')
p('当前装配共有 27 个顶层组件实例；含传感器子装配内部件共 35 个实例、31 种被引用的原生文档。下表用于理解装配，全量文件名、数量与映射见 CSV；不要把传感器总成和内部零件重复计入采购数量。')
table(['模块','零件与数量','作用或装配要点'],[
('基座与骨架','底板 ×1；龙门架 ×1','底板 215×215×8 mm；侧框连续承力，PCB 盒体不承担龙门架的必要载荷。'),
('运动支撑','滑台支架 ×1；ZTD 滑台 ×2','水平与竖直两个安装方向；同一滑台模型重复使用。'),
('触摸端连接','手指支架1 ×1；方块 ×1','沿用现有文件名；按整机内相对位置装配，不凭名称推断加工尺寸。'),
('yaw 旋转连接','电机支架、法兰轴、六孔圆盘，各 ×1','法兰轴与实际电机轴配合，圆盘连接六轴力传感器。'),
('电机与传感器','yaw 电机 ×1；HKVL-36 总成 ×1','购件；传感器内部模型不是待打印零件。电机驱动集成在电机内。'),
('灯架','固定吊耳 ×1；转动托架 ×1','灯架位于主板侧，横梁短槽用于位置微调，转动配合范围 0–60°。'),
('主板盒','框架、后盖四柱、倒装前盖，各 ×1','框架深 42 mm；柱高 20 mm；前后盖各 3 mm，总厚 48 mm。'),
('外置电源安装','电源托座 ×1；绑带 ×2','电源独立于 PCB 盒，位于对侧底部；托座承托，绑带约束。'),
('参考板卡','100×100 主板、80×80 板卡、25×20 摄像头等','占位模型用于检查空间；板厚、插头、安装柱和部分孔位待实物核实。'),
('模块与电源占位','U1/U5、插头包络、灯板、JSL 电源','U1 高约 14 mm，U5 高约 18 mm；电源外形 120×35×24 mm。')
],[80,174,249])
p('STL 范围','h2')
p('03_STL打印与占位 中有 20 个 STL：11 个既有结构件、8 个参考占位和 1 个 M3 螺纹试件。本次从当前源模型重新导出。手指支架、方块、yaw 电机支架等既有部件另有原生和 STEP 文件；其材料及加工方式不能仅凭 STL 清单确定。')
p('不要打印标为“参考占位”的 PCB、模块、电源或传感器购件来替代实物。采购数量与完整紧固件 BOM 尚未最终冻结。','small')

page();p('2 底板 运动组件与龙门架组装','h1')
p('建议先完成机械干装，确认运动、换布和工具空间，再装 PCB、线束与盖板。以下顺序以减少遮挡和重复拆装为目的。')
p('步骤 1 检查底板和紧固孔','h2')
p('辨认底板上下表面，平底圆柱沉孔朝向螺钉头部。当前 215 mm 底板已保留历史孔并新增侧舱、电源等固定孔；按部件实际安装位置选择对应孔，不要求把所有空孔都装上螺钉。先清理孔口、支撑残留和底面毛刺，检查平整度。')
p('步骤 2 装水平滑台和滑台支架','h2')
p('先将水平滑台、支架和底板定位。重点核对用户指定的四角孔：50×20 mm 矩形孔距。这组孔为贯穿连接，底板对应为 Ø3.5 通孔与 Ø6.5、深 3.5 mm 平底沉孔；支架曾扩孔补偿约 1 mm 的错位。先穿入四颗螺钉试配，再交叉逐步紧固。')
p('四角孔不提供内螺纹，须有螺母或其他螺纹承接件。螺钉朝向、螺母止转、垫片和最终长度应结合现有滑台实物确认；不能仅靠底板沉孔锁紧。此前的中心孔保留，不代替这组四角孔。')
p('步骤 3 装竖直滑台及连接件','h2')
p('按整机朝向把竖直滑台固定到滑台支架。用模型识别“方块”和“手指支架1”的安装位置，先保持可调，确认触摸端与传感器工作区的相对位置。连接完成后检查导轨运动方向和可达行程，避免把运动件固定到底板上。')
p('步骤 4 装 yaw 电机 轴套 圆盘和传感器','h2')
p('先装电机支架与实际电机，再装法兰轴和传感器六孔转接圆盘。核对实际轴径、锁紧方式、孔距和圆盘端面贴合。随后连接 HKVL-36 六轴力传感器，保持工具端与固定端方向一致，按传感器实际接口确定螺钉长度，避免顶到内部件。')
p('步骤 5 安装龙门架并校正','h2')
p('将龙门架放到底板对应孔位，先预紧，确认与运动支架不碰撞后再紧固。主板侧下部是承力框，主板盒装在框内并可单独拆下；不要靠前后盖或 PCB 代替结构连接。最后检查龙门架垂直、底板平稳、传感器轴线与接触方向一致。')
p('M4 固定处采用圆柱头内六角配平底沉孔，不使用旧版锥形沉头方案。螺钉具体长度须按当前实体叠层及螺母/螺纹承接深度计算，整机尚未建立全部螺钉实体。','small')

page();p('3 主板倒装和主板盒组装','h1')
pic('电控侧视图.png',310,250,'图 2 主板盒安装在侧下承力框内，前盖从装置外侧拆装。左下窗口与倒装开关对应。')
p('先理解倒装方向','h2')
p('主板在自身板面内旋转 180°，元件面仍朝前盖，不能翻成元件面朝后盖。装配中的 PCB、U1/U5 和接口包络已同步倒装；四个 PCB 孔仍与后盖四柱同轴，无须改孔。')
table(['顺序','操作','紧固方式'],[
('1','先打印 M3 双端试件，验证实际螺钉旋入和锁紧。','M3×0.5 实体打印内螺纹；未通过实物配合前先不整批打印。'),
('2','把后盖装到框架后侧。','4 颗 M3 螺钉穿过后盖 Ø3.4 通孔，拧入框架后端螺纹。'),
('3','按倒装方向把 PCB 放到后盖四柱上并固定。','4 颗 M3 螺钉穿过 PCB，拧入柱顶；按板厚与垫片确定长度。'),
('4','连接线束，检查模块高度、插头方向和线束余量。','背面插头名义余量约 2 mm；U5 前方约 2.4 mm。'),
('5','装前盖并确认开关能完整操作。','4 颗 M3 螺钉穿过前盖通孔，拧入框架前端螺纹。'),
('6','通过安装耳将盒体固定到承力框与底板。','安装耳保留 Ø4.5 通孔，使用 M4；准备螺母或螺纹承接件。')
],[34,245,224])
p('前盖窗为 21×27 mm；正视时中心距左边 22.5 mm、底边 42 mm。六条竖槽为 3×48 mm。框架四角柱前后各有 8 mm 螺纹段，盖板螺钉分别从两端拧入，不需要在柱内装螺母。盖板使用 M3×8 时，穿过 3 mm 盖板后进入约 5 mm（不含垫片）。')
p('以上开关和插头位置以现有占位包络为依据；装盖前用实物确认开关行程、螺钉端部和线束没有顶碰。','small')

page();p('4 摄像头 灯架 电源和走线','h1')
p('摄像头与侧面板卡','h2')
p('K230 板卡计划靠近摄像头安装在龙门架上，以适应约 10 cm 的摄像头排线。当前模型同时保留横梁下 25×20 mm 摄像头模块占位，以及侧面 80×80 mm 板卡占位，两者不是重复零件。')
p('80×80 mm 板厚暂定 1.6 mm，未定义板载元件、散热器、接口或真实安装孔，也未建隔离柱。先用实物确认板卡孔位和板面离支架距离，再配隔离柱安装；不要照占位板直接制孔。横梁已有摄像头 4 个 Ø2.2 mm 孔，孔距 21×16 mm，亦应与实际摄像头模块核对。')
p('补光灯与调角托架','h2')
p('固定吊耳装在主板侧横梁的四条微调短槽处。当前槽为 9.4×3.4 mm、孔组中心距 34×18 mm。先预紧固定吊耳，再装转动托架、转轴/锁紧螺钉和实际灯板，灯光朝向织物工作区。')
p('转动托架上的原两孔已连为短槽，用于灯板安装位置调整。转动配合范围为 0–60°。本次重建后由采集时约 50.2° 转到 60°限位，转轴位置不变。保存姿态不是强制装配角度，实物可在范围内调整。调角后确认摄像头视野、光斑和手指运动不受遮挡，再锁紧。')
p('电源托座','h2')
p('电源为 JSL-60-12，标称 12 V / 5 A、60 W，外形占位 120×35×24 mm；电源外置于主板盒，位于底板另一侧。先将托座固定到底板，再把电源放入托座，用两条实际绑带穿过预留通道固定。托座凸筋用于承托和间隔，不能单独替代绑带的锁紧作用。')
p('原生装配中的电源、托座和两条绑带在交付采集时为隐藏状态，零件并未删除；可在装配树中显示它们。整机 STEP 和本说明总览图显示了这些组件。绑带模型仅为包络，使用实际绑带，不按该模型打印绑带。')
p('走线和装配后检查','h2')
p('先接板卡上装盒后不易接近的插头，再整理线束。固定段利用侧壁穿线槽布线；运动段保留随行余量并设置应力释放。避免排线被盖板夹住，避免线束擦导轨、联轴器、传感器或灯架转轴。不要用拉紧线束的方式限定滑台行程。')
p('更换织物的操作通道需要实机检查。先在不加载的条件下检查水平和竖直行程、yaw 转动、灯架调角以及开盖空间，再按设备操作规程进行后续调试。电源市电接线、接地与端子防护应按电源说明书落实；本文件不作为电气接线图。')

page();p('5 紧固件 验收与文件说明','h1')
table(['位置','规格与数量','当前确认程度'],[
('前盖与框架','M3 螺钉 4 颗，建议试配 M3×8','Ø3.4 通孔；框架端部为 M3×0.5、8 mm 螺纹段。'),
('后盖与框架','M3 螺钉 4 颗，建议试配 M3×8','与前端独立拧入；装入约 5 mm，不含垫片。'),
('PCB 与后盖四柱','M3 螺钉 4 颗','长度根据实际 PCB、垫片选取；不要顶到孔底。'),
('盒耳与底板侧框','M4 固定螺钉 2 颗','孔已对位，仍需实物确认长度与螺纹承接方式。'),
('水平滑台四角连接','M3 贯穿连接 4 组','50×20 mm 孔距；配套螺母/承接件及工具空间需落实。'),
('其他连接','按 CAD 孔位、购件接口与实物叠层配套','不把传感器子装配中已有的 3 颗 M3×8 视为全机螺钉 BOM。')
],[90,180,233])
p('交付与验证范围','h2')
p('原生模型：32 个 SW2024 SLD 文件（30 个零件、2 个装配）与 2 个关联 STEP 源文件。保存返回错误 0、警告 0；检查最终文件版本为 17000（2024）。当前有效装配依赖位于同一模型目录内。yaw 电机支架副本的旧装配关联已断开，几何体积不变；历史路径可能仍显示在引用记录中。')
p('STEP：整机含电源与托座的 AP214 文件，加 31 份单件/子装配 STEP。通用格式保留交换几何和位置，但不等同于原生草图、配合或运动限位。需要继续设计时优先打开原生装配。')
p('STL：从当前源文件重新导出 20 个文件，毫米单位。打印文件不具有原生建模特征。底板为 215×215 mm，在 220 mm 打印平台上每侧只余 2.5 mm，应先核对切片有效区域与裙边设置。')
p('当前引用零件的实体有效性已检查。11 月 14 日倒装装配记录为 27 个相关实体有效、61 对候选无超过 0.01 mm³ 的干涉；该记录仅覆盖保存姿态，不代表全行程、强度、打印寿命或实物线束验证。交付时未重新设计结构，也未改变 PCB 电路。')
p('队友装配验收','h2')
p('检查四柱与 PCB 孔对齐、左下开关可操作、螺钉不顶板、盖板不压模块、底板不翘曲；检查传感器方向、机械运动间隙、换布通道、灯光与视野。80×80 板卡孔位、隔离柱、所有未定螺钉长度以及真实插头/线束空间需在实物装配时完成确认。')
p('文件导航：01 为 SW2024 原生模型；02 为 STEP；03 为 STL；04 为本说明、零件 CSV、预览图片；05 为版本与文件校验记录。当前源文件路径仅写入追溯记录，不是队友电脑必须存在的目录。','small')
p('兼容性依据：SOLIDWORKS 2025 官方帮助“Save SOLIDWORKS Documents as Previous Versions”；本次通过原生另存功能实际转换，并核验文件版本。https://help.solidworks.com/2025/english/SolidWorks/sldworks/c_Save_SW_Docs_Previous_Versions.htm','small')

def footer(c,doc):
 c.setFont('Song',8);c.setFillColor(colors.HexColor('#667782'));c.drawString(46,26,'DataTouch 结构组装交付  |  2026-11-16');c.drawRightString(A4[0]-46,26,str(doc.page))
pdf=docs/'DataTouch_当前整机结构与组装说明.pdf'
SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=46,rightMargin=46,topMargin=42,bottomMargin=44,title='DataTouch 当前整机结构与组装说明',author='DataTouch 项目').build(story,onFirstPage=footer,onLaterPages=footer)
(docs/'DataTouch_当前整机结构与组装说明.md').write_text('\n'.join(md),encoding='utf-8')
(out/'先读我.txt').write_text('DataTouch 整机交付 2026-11-16\n\n先阅读 04_说明与清单/DataTouch_当前整机结构与组装说明.pdf。\n\n整包解压后，用 SolidWorks 2024 打开 01_SW2024原生模型/整机_主板倒装_左下开关窗.SLDASM。不要单独发送或移动这个装配文件，需保留所有同目录零件和关联 STEP。\n\n主板倒装 180°，元件朝前盖；左下开关窗，六条竖槽。框架与后盖沿用 48 mm 盒体版本。\n\n电源、托座、绑带在原生装配中处于隐藏状态，可在树中显示；整机 STEP 已包括它们。\n\n模型已另存为 2024 并核验版本，但未在对方实际安装的 SW2024 中启动测试。备用几何文件见 02_STEP通用格式。\n\n打印请使用 03_STL打印与占位/01_结构件；02_参考占位_不用于加工 中的文件不能作为实物制造依据。先打印 M3 螺纹试件验证配合。\n',encoding='utf-8-sig')
print('MANUAL_CREATED',pdf,'BOM_ROWS',len(records))
