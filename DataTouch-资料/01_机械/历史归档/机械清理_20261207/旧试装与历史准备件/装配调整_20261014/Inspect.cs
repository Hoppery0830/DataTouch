using System;using System.IO;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class Inspect14 {
 public static void Run(string root,string disk){
 ISldWorks sw;try{sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");}catch{sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));}sw.Visible=true;int e=0,w=0;
 var d=(IModelDoc2)sw.OpenDoc6(Path.Combine(root,"\u7ec7\u7269\u8212\u9002\u5ea6\u6d4b\u91cf\u88c5\u7f6e_HKVL\u60ac\u4f38\u5e73\u53f0V2_\u8bd5\u88c5.SLDASM"),2,3,"",ref e,ref w);if(d==null)throw new Exception("Open assembly "+e);var a=(IAssemblyDoc)d;a.ResolveAllLightWeightComponents(false);
 foreach(var ob in (object[])a.GetComponents(true)){var c=(IComponent2)ob;Console.WriteLine("COMP "+c.Name2+" FIXED="+c.IsFixed()+" PATH="+c.GetPathName());Console.WriteLine("MATRIX="+string.Join(",",(double[])c.Transform2.ArrayData));Console.WriteLine("BOX="+string.Join(",",(double[])c.GetBox(false,false)));
 var p=c.GetModelDoc2() as IPartDoc;if(p!=null && c.Name2.StartsWith("ZTD")){var bs=(object[])p.GetBodies2(0,false);Console.WriteLine("SLIDE_BODIES="+bs.Length);foreach(var bo in bs){var b=(IBody2)bo;Console.WriteLine("BODY "+b.Name+" box="+string.Join(",",(double[])b.GetBodyBox()));}var md=(IModelDoc2)c.GetModelDoc2();for(var f=(IFeature)md.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())Console.WriteLine("SLIDE_FEATURE "+f.Name+" "+f.GetTypeName2());}
 }
 var diskDoc=(IModelDoc2)sw.OpenDoc6(disk,1,3,"",ref e,ref w);if(diskDoc==null)throw new Exception("Disk open "+e);foreach(var bo in (object[])((IPartDoc)diskDoc).GetBodies2(0,false)){var b=(IBody2)bo;Console.WriteLine("DISK_BODY "+b.Name+" box="+string.Join(",",(double[])b.GetBodyBox()));}
 for(var f=(IFeature)diskDoc.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())Console.WriteLine("DISK_FEATURE "+f.Name+" "+f.GetTypeName2());
 }
}
