using System;
using System.IO;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;
public class RevisePlatform {
 static IModelDoc2 d; static IFeature plane;
 static void Begin(){d.ClearSelection2(true);plane.Select2(false,0);d.SketchManager.InsertSketch(true);d.SketchManager.AddToDB=true;}
 static void End(string name){d.SketchManager.AddToDB=false;d.SketchManager.InsertSketch(true);IFeature last=null;for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())last=f;last.Name=name;d.ClearSelection2(true);last.Select2(false,0);}
 static void Cut(string name,double depth,double top){
  var f=d.FeatureManager.FeatureCut3(true,false,false,0,0,depth,0,false,false,false,false,0,0,false,false,false,false,false,true,true,false,false,false,3,top,false);
  if(f==null)throw new Exception("Cut failed: "+name);f.Name=name;
 }
 public static void Run(string source,string target,string dir){
  ISldWorks sw;try{sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");}catch{sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));}sw.Visible=true;int e=0,w=0;
  if(File.Exists(target))throw new Exception("Target exists; will not overwrite");
  var orig=(IModelDoc2)sw.OpenDoc6(source,1,3,"",ref e,ref w);if(orig==null)throw new Exception("Source open failed "+e);
  if(!orig.Extension.SaveAs(target,0,3,null,ref e,ref w))throw new Exception("Copy failed "+e);
  d=(IModelDoc2)sw.OpenDoc6(target,1,1,"",ref e,ref w);if(d==null)throw new Exception("Copy open failed "+e);
  sw.ActivateDoc3(d.GetTitle(),false,0,ref e);
  for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())if(f.GetTypeName2()=="RefPlane"){plane=f;break;}
  // Remove the entire annulus below Z=21. Only the 44 mm central support
  // remains below the 6 mm cantilevered deck. Central original holes survive.
  Begin();d.SketchManager.CreateCornerRectangle(-.051,-.051,0,.051,.051,0);d.SketchManager.CreateCornerRectangle(-.022,-.022,0,.022,.022,0);
  End("R11_Outside44_UndersideRelief_Sketch");Cut("R11_Outside44_RemoveBelowZ21",.021,.021);
  Begin();foreach(int sx in new int[]{-1,1})foreach(int sy in new int[]{-1,1})d.SketchManager.CreateCircleByRadius(sx*.038,sy*.036,0,.0016);
  End("R11_4x_M3_Clearance_D3p2_Centres76x72");Cut("R11_4x_D3p2_ThroughDeck6",.006,.027);
  d.ClearSelection2(true);d.ForceRebuild3(false);
  var bodies=(object[])((IPartDoc)d).GetBodies2(0,false);if(bodies.Length!=1)throw new Exception("Expected one solid");var b=(IBody2)bodies[0];
  Console.WriteLine("BODY_CHECK="+b.Check2());Console.WriteLine("BBOX="+string.Join(",",(double[])b.GetBodyBox()));Console.WriteLine("VOLUME_MM3="+((double[])b.GetMassProperties(1000))[3]*1e9);
  for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())if(f.Name.StartsWith("R11_")){bool warn=false;Console.WriteLine("FEATURE "+f.Name+" ERROR="+f.GetErrorCode2(out warn)+" WARNING="+warn);}
  d.SetUserPreferenceToggle(5,false);d.SetUserPreferenceToggle(6,false);d.SetUserPreferenceToggle(196,false);
  d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();
  if(!d.Save3(1,ref e,ref w))throw new Exception("Save failed "+e);Console.WriteLine("SAVE_OK e="+e+" w="+w);
  Console.WriteLine("STEP="+d.Extension.SaveAs(Path.Combine(dir,"HKVL36_CantileverPlatform_V2.step"),0,1,null,ref e,ref w)+" e="+e+" w="+w);
  d.SaveBMP(Path.Combine(dir,"isometric.bmp"),1600,1200);
  d.ShowNamedView2("",4);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dir,"side.bmp"),1600,1200);
  d.ShowNamedView2("",2);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dir,"underside.bmp"),1600,1200);
  d.ShowNamedView2("",7);d.ViewZoomtofit2();sw.Visible=true;
 }
}


