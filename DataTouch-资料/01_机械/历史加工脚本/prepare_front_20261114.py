from pathlib import Path
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型')
old=b/'主板盒_M3打印螺纹_减薄48mm_20261112'
w=b/'主板盒前盖_左下开口_竖槽_20261114'
w.mkdir(exist_ok=True)
s=(old/'ThreadBuild.cs').read_text(encoding='utf-8-sig')
method='''
 public static void FrontRevision(string output){Setup(output);
 New();Box("Front_Panel_3mm",0,0,45,126,132,3);
 Holes(48,3.4,coverHoles,3,"Front_Cover_Clearance_D3p4");
 XY(48);R(12,28,21,27);Cut("Lower_Left_Window_21x27",3);
 XY(48);for(int i=0;i<6;i++)R(50.5+i*8,64.5,3,48);Cut("Six_Vertical_Vents_3x48_Pitch8",3);
 Save("主板盒_前盖_左下开口_六竖槽",.7,.78,.84);
 d.ShowNamedView2("",1);d.ViewZoomtofit2();d.GraphicsRedraw2();
 d.SaveBMP(Path.Combine(dir,"前盖正视图.bmp"),1000,1100);
 Log("FRONT_REVISION_DONE");}
'''
s=s[:s.rfind('}')]+method+'}\n'
(w/'FrontBuild.cs').write_text(s,encoding='utf-8-sig')
(w/'ExportCurrentSTL.cs').write_bytes((old/'ExportCurrentSTL.cs').read_bytes())
(w/'新建零件清单.txt').write_text(str(w/'主板盒_前盖_左下开口_六竖槽.SLDPRT'),encoding='utf-8-sig')
ps=f'''$ErrorActionPreference='Stop'
Add-Type -Path 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
Add-Type -Path '{w / 'FrontBuild.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::FrontRevision('{w}')
Add-Type -Path '{w / 'ExportCurrentSTL.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('{w}')
'''
(w/'build.ps1').write_text(ps,encoding='utf-8-sig')
print(w)
