from pathlib import Path
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型'); old=b/'主板盒_M3打印螺纹_减薄48mm_20261112'; w=b/'主板盒前盖_开关对位修正版_20261114'; w.mkdir(exist_ok=True)
s=(old/'ThreadBuild.cs').read_text(encoding='utf-8-sig')
method=r'''
 public static void CorrectFront(string output){Setup(output);
 var assembly=Open(@"D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒_M3打印螺纹_减薄48mm_20261112\整机_主板盒48mm_M3打印螺纹.SLDASM",2);
 var asm=(IAssemblyDoc)assembly;asm.ResolveAllLightWeightComponents(false);
 IComponent2 front=null, plugs=null;
 foreach(var ob in (object[])asm.GetComponents(true)){var c=(IComponent2)ob;if(c.Name2.StartsWith("主板盒_前盖"))front=c;if(c.Name2.StartsWith("接口及插头"))plugs=c;}
 if(front==null||plugs==null)throw new Exception("Missing components");
 double[] switchBox=null;
 var pd=(IPartDoc)plugs.GetModelDoc2();
 foreach(var ob in (object[])pd.GetBodies2(0,false)){var body=(IBody2)((IBody2)ob).Copy();body.ApplyTransform(plugs.Transform2);body.ApplyTransform((MathTransform)front.Transform2.Inverse());var bb=(double[])body.GetBodyBox();Log("CONNECTOR_IN_COVER "+string.Join(",",bb));if(switchBox==null||bb[5]>switchBox[5])switchBox=bb;}
 if(switchBox[5]<.045)throw new Exception("No protruding switch");
 double x=(switchBox[0]+switchBox[3])*500-10.5,y=(switchBox[1]+switchBox[4])*500-13.5;
 if((switchBox[3]-switchBox[0])*1000>15.01||(switchBox[4]-switchBox[1])*1000>20.01)throw new Exception("Unexpected switch size");
 Log("SWITCH_BOX_MM "+string.Join(",",Array.ConvertAll(switchBox,v=>v*1000)));Log("WINDOW_LOWER_LEFT_MM "+x+","+y+" SIZE 21,27");
 New();Box("Front_Panel_3mm",0,0,45,126,132,3);Holes(48,3.4,coverHoles,3,"Front_Cover_Clearance_D3p4");
 XY(48);R(x,y,21,27);Cut("Window_Aligned_To_Assembly_Switch",3);
 XY(48);for(int i=0;i<6;i++)R(32.5+i*8,19.5,3,48);Cut("Six_Vertical_Vents_3x48_Pitch8",3);
 string part=Save("主板盒_前盖_开关对位_六竖槽",.7,.78,.84);
 d.ClearSelection2(true);d.SetUserPreferenceToggle(198,true);d.ShowNamedView2("",1);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dir,"前盖正视图.bmp"),1000,1100);
 Activate(assembly);string ap=Path.Combine(dir,"整机_前盖开关对位_六竖槽.SLDASM");if(File.Exists(ap))throw new Exception("Assembly already exists");
 if(!assembly.Extension.SaveAs(ap,0,3,null,ref e,ref w))throw new Exception("Assembly copy");Activate(Open(ap,2));asm=(IAssemblyDoc)d;
 bool replaced=false;foreach(var ob in (object[])asm.GetComponents(true)){var c=(IComponent2)ob;if(c.Name2.StartsWith("主板盒_前盖")){d.ClearSelection2(true);c.Select4(false,null,false);if(!asm.ReplaceComponents2(part,"",true,0,true))throw new Exception("Replace failed");replaced=true;break;}}
 if(!replaced)throw new Exception("No lid replaced");d.ForceRebuild3(false);if(!d.Save3(1,ref e,ref w))throw new Exception("Assembly save");Log("ALIGNED_FRONT_DONE");}
'''
s=s[:s.rfind('}')]+method+'}\n'; (w/'CorrectFront.cs').write_text(s,encoding='utf-8-sig')
(w/'ExportCurrentSTL.cs').write_bytes((old/'ExportCurrentSTL.cs').read_bytes())
(w/'新建零件清单.txt').write_text(str(w/'主板盒_前盖_开关对位_六竖槽.SLDPRT'),encoding='utf-8-sig')
check=(old/'CompactCheck.cs').read_text(encoding='utf-8-sig').replace('整机_主板盒48mm_M3打印螺纹.SLDASM','整机_前盖开关对位_六竖槽.SLDASM'); (w/'CompactCheck.cs').write_text(check,encoding='utf-8-sig')
ps=f'''$ErrorActionPreference='Stop'
Add-Type -Path 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
Add-Type -Path '{w / 'CorrectFront.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::CorrectFront('{w}')
Add-Type -Path '{w / 'ExportCurrentSTL.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('{w}')
Add-Type -Path '{w / 'CompactCheck.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[CompactCheck]::Run('{w}')
'''
(w/'build.ps1').write_text(ps,encoding='utf-8-sig')
print('Prepared')
