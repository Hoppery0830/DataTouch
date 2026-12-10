from pathlib import Path
b=Path(r'D:\Develop\ESP32CODE\DataTouch\3D模型'); old=b/'主板盒_M3打印螺纹_减薄48mm_20261112'; w=b/'主板倒装_左下开关窗_20261114'; w.mkdir(exist_ok=True)
s=(b/'主板盒前盖_开关对位修正版_20261114'/'CorrectFront.cs').read_text(encoding='utf-8-sig')
s=s.replace('public static void CorrectFront(string output)','public static void InvertedFront(string output)')
start=''' var asm=(IAssemblyDoc)assembly;asm.ResolveAllLightWeightComponents(false);'''
s=s.replace(start,''' string ap=Path.Combine(dir,"整机_主板倒装_左下开关窗.SLDASM");if(File.Exists(ap))throw new Exception("Assembly exists");
 if(!assembly.Extension.SaveAs(ap,0,3,null,ref e,ref w))throw new Exception("Assembly copy");assembly=Open(ap,2);Activate(assembly);
 var asm=(IAssemblyDoc)assembly;asm.ResolveAllLightWeightComponents(false);''')
needle=''' if(front==null||plugs==null)throw new Exception("Missing components");'''
s=s.replace(needle,needle+'''
 var frameTx=front.Transform2;var inv=(MathTransform)frameTx.Inverse();int moved=0;
 foreach(var ob in (object[])asm.GetComponents(true)){var c=(IComponent2)ob;var name=c.Name2;
 if(!(name.StartsWith("PCBv3_1")||name.StartsWith("U1_U5")||name.StartsWith("接口及插头")))continue;
 var orig=c.Transform2;var pts=new double[4][];
 for(int i=0;i<4;i++){double[] q=new double[3];if(i>0)q[i-1]=1;
 var q1=(MathPoint)((MathPoint)mu.CreatePoint(q)).MultiplyTransform(orig);
 var loc=(double[])((MathPoint)q1.MultiplyTransform(inv)).ArrayData;loc[0]=.126-loc[0];loc[1]=.132-loc[1];
 pts[i]=(double[])((MathPoint)((MathPoint)mu.CreatePoint(loc)).MultiplyTransform(frameTx)).ArrayData;}
 double[] tx=new double[16];for(int i=0;i<3;i++)for(int j=0;j<3;j++)tx[i*3+j]=pts[i+1][j]-pts[0][j];
 for(int j=0;j<3;j++)tx[9+j]=pts[0][j];tx[12]=1;MoveFixed(asm,c,(MathTransform)mu.CreateTransform(tx));moved++;
 if(name.StartsWith("PCBv3_1"))foreach(var hole in boardHoles){var hp=(MathPoint)((MathPoint)mu.CreatePoint(new double[]{hole[0]/1000,hole[1]/1000,.025})).MultiplyTransform(c.Transform2);var hpv=(double[])((MathPoint)hp.MultiplyTransform(inv)).ArrayData;
 double best=1;foreach(var post in boardHoles){double dx=hpv[0]-post[0]/1000,dy=hpv[1]-post[1]/1000;best=Math.Min(best,Math.Sqrt(dx*dx+dy*dy));}if(best>1e-7)throw new Exception("Mount misalignment");Log("BOARD_POST_ALIGNMENT_MM "+best*1000);}
 Log("ROTATED_180 "+name);}
 if(moved!=3)throw new Exception("Rotated group count "+moved);
''')
s=s.replace('R(32.5+i*8,19.5,3,48)','R(50.5+i*8,64.5,3,48)')
s=s.replace('主板盒_前盖_开关对位_六竖槽','主板盒_前盖_倒装左下开关窗_六竖槽')
late=''' Activate(assembly);string ap=Path.Combine(dir,"整机_前盖开关对位_六竖槽.SLDASM");if(File.Exists(ap))throw new Exception("Assembly already exists");
 if(!assembly.Extension.SaveAs(ap,0,3,null,ref e,ref w))throw new Exception("Assembly copy");Activate(Open(ap,2));asm=(IAssemblyDoc)d;'''
assert late in s
s=s.replace(late,' Activate(assembly);asm=(IAssemblyDoc)d;')
s=s.replace('Log("ALIGNED_FRONT_DONE")','Log("INVERTED_FRONT_DONE")')
(w/'InvertedFront.cs').write_text(s,encoding='utf-8-sig')
(w/'ExportCurrentSTL.cs').write_bytes((old/'ExportCurrentSTL.cs').read_bytes())
(w/'新建零件清单.txt').write_text(str(w/'主板盒_前盖_倒装左下开关窗_六竖槽.SLDPRT'),encoding='utf-8-sig')
check=(old/'CompactCheck.cs').read_text(encoding='utf-8-sig').replace('整机_主板盒48mm_M3打印螺纹.SLDASM','整机_主板倒装_左下开关窗.SLDASM');(w/'CompactCheck.cs').write_text(check,encoding='utf-8-sig')
ps=f'''$ErrorActionPreference='Stop'
Add-Type -Path 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
Add-Type -Path '{w / 'InvertedFront.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::InvertedFront('{w}')
Add-Type -Path '{w / 'ExportCurrentSTL.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('{w}')
Add-Type -Path '{w / 'CompactCheck.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'
[CompactCheck]::Run('{w}')
'''
(w/'build.ps1').write_text(ps,encoding='utf-8-sig')
pack=(old/'RepackOnly.cs').read_text(encoding='utf-8-sig').replace('整机_主板盒48mm_M3打印螺纹.SLDASM','整机_主板倒装_左下开关窗.SLDASM');(w/'RepackOnly.cs').write_text(pack,encoding='utf-8-sig')
(w/'repack.ps1').write_text(f"Add-Type -Path 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'\nAdd-Type -Path '{w / 'RepackOnly.cs'}' -ReferencedAssemblies 'F:\\SW2025\\SOLIDWORKS\\SolidWorks.Interop.sldworks.dll'\n[RepackOnly]::Run('{w}')",encoding='utf-8-sig')
print('Prepared')
