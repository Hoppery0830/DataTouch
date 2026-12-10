using System;using System.IO;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class SensorHoles14 {
 public static void Run(){var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");var d=(IModelDoc2)sw.ActiveDoc;var a=(IAssemblyDoc)d;
 foreach(var ob in (object[])a.GetComponents(false)){var c=(IComponent2)ob;var box=(double[])c.GetBox(false,false);Console.WriteLine("MIN_Y "+c.Name2+" "+box[1]);
 if(!c.Name2.Contains("\u5f39\u6027\u4f53"))continue;Console.WriteLine("MATRIX "+string.Join(",",(double[])c.Transform2.ArrayData));
 var p=c.GetModelDoc2() as IPartDoc;if(p==null)continue;
 foreach(var bo in (object[])p.GetBodies2(0,false))foreach(var fo in (object[])((IBody2)bo).GetFaces()){var face=(IFace2)fo;var surf=(ISurface)face.GetSurface();if(!surf.IsCylinder())continue;var cp=(double[])surf.CylinderParams;if(cp[6]>.002||cp[6]<.0008||Math.Abs(cp[5])<.99)continue;Console.WriteLine("CYL "+c.Name2+" "+string.Join(",",cp));}
 }
 }
}

