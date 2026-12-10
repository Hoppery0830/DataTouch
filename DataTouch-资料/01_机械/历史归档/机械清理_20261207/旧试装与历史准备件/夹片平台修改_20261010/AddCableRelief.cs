using System;
using System.IO;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;
public class AddCableRelief {
 public static void Run(string path,string dir){
  var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;
  var d=(IModelDoc2)sw.OpenDoc6(path,1,1,"",ref e,ref w);sw.ActivateDoc3(d.GetTitle(),false,0,ref e);
  if(((IPartDoc)d).FeatureByName("R10_CableRelief_Z6to16")!=null)throw new Exception("Already relieved");
  IFeature plane=null;for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())if(f.GetTypeName2()=="RefPlane"){plane=f;break;}
  d.ClearSelection2(true);plane.Select2(false,0);d.SketchManager.InsertSketch(true);
  d.SketchManager.CreateCornerRectangle(.019,-.014,0,.050,.008,0);d.SketchManager.InsertSketch(true);
  IFeature last=null;for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())last=f;
  last.Name="R10_CableRelief_X19to50_Yminus14to8";d.ClearSelection2(true);last.Select2(false,0);
  var cut=d.FeatureManager.FeatureCut3(true,false,false,0,0,.010,0,false,false,false,false,0,0,false,false,false,false,false,true,true,false,false,false,3,.016,false);
  if(cut==null)throw new Exception("Relief failed");cut.Name="R10_CableRelief_Z6to16";
  d.ClearSelection2(true);d.ForceRebuild3(false);Console.WriteLine("SAVE="+d.Save3(1,ref e,ref w));
  Console.WriteLine("STEP="+d.Extension.SaveAs(Path.Combine(dir,"HKVL36_ClampPlatform_100x100.step"),0,1,null,ref e,ref w)+" e="+e);
  var bodies=(object[])((IPartDoc)d).GetBodies2(0,false);Console.WriteLine("BODIES="+bodies.Length+" CHECK="+((IBody2)bodies[0]).Check2());
 }
}
