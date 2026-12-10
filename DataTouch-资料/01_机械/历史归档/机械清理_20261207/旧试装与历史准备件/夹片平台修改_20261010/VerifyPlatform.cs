using System;
using System.IO;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;
public class VerifyPlatform {
 public static void Run(string bracketPath,string sensorPath,string outputDir){
  var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;
  var d=(IModelDoc2)sw.OpenDoc6(bracketPath,1,1,"",ref e,ref w);
  var mainBody=(IBody2)((object[])((IPartDoc)d).GetBodies2(0,false))[0];
  var sensor=(IModelDoc2)sw.OpenDoc6(sensorPath,2,3,"",ref e,ref w);
  var math=(IMathUtility)sw.GetMathUtility();
  var sensorToBracket=(MathTransform)math.CreateTransform(new double[]{0,1,0,-1,0,0,0,0,1,0,0,.006,1,0,0,0});
  foreach(var ob in (object[])((IAssemblyDoc)sensor).GetComponents(false)){
   var comp=(IComponent2)ob;var part=comp.GetModelDoc2() as IPartDoc;if(part==null)continue;
   var bodies=part.GetBodies2(0,false) as object[];if(bodies==null)continue;
   double overlap=0;int lastError=0;
   foreach(var bo in bodies){var b=(IBody2)((IBody2)bo).Copy();b.ApplyTransform(comp.Transform2);b.ApplyTransform(sensorToBracket);
    var a=(IBody2)mainBody.Copy();var pieces=a.Operations2(15901,b,out lastError) as object[];
    if(pieces!=null)foreach(var po in pieces)overlap+=((double[])((IBody2)po).GetMassProperties(1000))[3]*1e9;
   }
   Console.WriteLine("INTERSECTION "+comp.Name2+" mm3="+overlap+" code="+lastError);
  }
  sw.ActivateDoc3(d.GetTitle(),false,0,ref e);
  for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature()){
   if(f.Name.StartsWith("R10_")){bool warning=false;Console.WriteLine("FEATURE "+f.Name+" error="+f.GetErrorCode2(out warning)+" warning="+warning);}
  }
  d.SetUserPreferenceToggle(5,false);d.SetUserPreferenceToggle(6,false);d.SetUserPreferenceToggle(196,false);
  d.ClearSelection2(true);d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();
  d.SaveBMP(Path.Combine(outputDir,"platform_isometric.bmp"),1600,1200);
  d.ShowNamedView2("",1);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(outputDir,"platform_top.bmp"),1600,1200);
  d.ShowNamedView2("",7);d.ViewZoomtofit2();Console.WriteLine("SAVE="+d.Save3(1,ref e,ref w));
 }
}

