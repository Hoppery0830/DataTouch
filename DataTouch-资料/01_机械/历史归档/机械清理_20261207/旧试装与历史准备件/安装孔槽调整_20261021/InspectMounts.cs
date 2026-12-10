using System;using System.IO;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class InspectMounts {
 public static void Run(string root,string output){
 ISldWorks sw;try{sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");}catch{sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));}sw.Visible=true;int e=0,w=0;
 string[] names={"30mm\u5e95\u5ea7.SLDPRT","\u9f99\u95e8\u67b6\u5efa\u6a21.SLDPRT","\u88c5\u7f6e\u5e95\u677f_300x300x8.SLDPRT"};
 foreach(string name in names){var d=(IModelDoc2)sw.OpenDoc6(Path.Combine(root,"\u96f6\u4ef6",name),1,3,"",ref e,ref w);if(d==null)throw new Exception("Cannot open "+name+" "+e);Console.WriteLine("PART "+name);
 foreach(var bo in (object[])((IPartDoc)d).GetBodies2(0,false)){var b=(IBody2)bo;Console.WriteLine("BOX="+string.Join(",",(double[])b.GetBodyBox()));foreach(var fo in (object[])b.GetFaces()){var face=(IFace2)fo;var s=(ISurface)face.GetSurface();if(s.IsPlane())Console.WriteLine("PLANE_BOX="+string.Join(",",(double[])face.GetBox()));if(s.IsCylinder())Console.WriteLine("CYL="+string.Join(",",(double[])s.CylinderParams));}}
 for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature()){string type=f.GetTypeName2();if(type=="ProfileFeature"||type=="Extrusion"||type=="ICE"){Console.WriteLine("FEATURE "+f.Name+" "+type);var dd=(IDisplayDimension)f.GetFirstDisplayDimension();while(dd!=null){var dm=(IDimension)dd.GetDimension2(0);Console.WriteLine("DIM "+dm.FullName+"="+dm.SystemValue);dd=(IDisplayDimension)f.GetNextDisplayDimension(dd);}}}
 sw.ActivateDoc3(d.GetTitle(),false,0,ref e);d.ClearSelection2(true);d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(output,name.StartsWith("30")?"base_original.bmp":name.StartsWith("\u9f99")?"gantry_original.bmp":"plate_original.bmp"),1500,1100);
 }
 foreach(string file in Directory.GetFiles(root,"*.SLDASM")){if(!file.Contains("20261014")&&!file.Contains("V3"))continue;var d=(IModelDoc2)sw.OpenDoc6(file,2,3,"",ref e,ref w);if(d==null){Console.WriteLine("ASM_FAILED "+file);continue;}Console.WriteLine("ASSEMBLY "+file);foreach(var ob in (object[])((IAssemblyDoc)d).GetComponents(true)){var c=(IComponent2)ob;Console.WriteLine("COMP "+c.Name2+" PATH="+c.GetPathName());if(c.Name2.StartsWith("30mm")||c.Name2.Contains("\u5e95\u677f")||c.Name2.Contains("\u9f99\u95e8"))Console.WriteLine("MATRIX="+string.Join(",",(double[])c.Transform2.ArrayData));}}
 }
}
