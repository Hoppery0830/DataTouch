using System;
using System.IO;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;
public class TrialAssembly {
 public static void Run(string source,string target,string replacement,string output){
  ISldWorks sw;try{sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");}catch{sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));}sw.Visible=true;
  int e=0,w=0;if(File.Exists(target))throw new Exception("Trial file exists");
  var original=(IModelDoc2)sw.OpenDoc6(source,2,3,"",ref e,ref w);if(original==null)throw new Exception("Assembly open failed "+e);
  if(!original.Extension.SaveAs(target,0,3,null,ref e,ref w))throw new Exception("Assembly copy failed "+e);
  var d=(IModelDoc2)sw.OpenDoc6(target,2,1,"",ref e,ref w);if(d==null)throw new Exception("Trial open failed "+e);sw.ActivateDoc3(d.GetTitle(),false,0,ref e);
  var a=(IAssemblyDoc)d;IComponent2 old=null;
  foreach(var ob in (object[])a.GetComponents(true)){var c=(IComponent2)ob;Console.WriteLine("TOP "+c.Name2+" FILE="+c.GetPathName());if(c.Name2.StartsWith("HKVL36_Bracket_Yaw16"))old=c;}
  if(old==null)throw new Exception("Bracket not found");
  var oldMatrix=(double[])old.Transform2.ArrayData;Console.WriteLine("OLD_MATRIX="+string.Join(",",oldMatrix));Console.WriteLine("OLD_FIXED="+old.IsFixed());
  d.ClearSelection2(true);if(!old.Select4(false,null,false))throw new Exception("Selection failed");
  if(!a.ReplaceComponents2(replacement,"",false,0,true))throw new Exception("Replace failed");
  IComponent2 current=null;int found=0;
  foreach(var ob in (object[])a.GetComponents(true)){var c=(IComponent2)ob;if(string.Equals(c.GetPathName(),replacement,StringComparison.OrdinalIgnoreCase)){current=c;found++;}}
  if(found!=1)throw new Exception("Replacement count="+found);
  var newMatrix=(double[])current.Transform2.ArrayData;double delta=0;for(int i=0;i<13;i++)delta=Math.Max(delta,Math.Abs(oldMatrix[i]-newMatrix[i]));
  Console.WriteLine("TRANSFORM_DELTA="+delta);if(delta>1e-8)throw new Exception("Replacement moved; needs review");
  d.ClearSelection2(true);d.ForceRebuild3(false);
  for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature()){
   bool warn=false;int error=f.GetErrorCode2(out warn);if(error!=0||warn)Console.WriteLine("FEATURE_STATUS "+f.Name+" error="+error+" warn="+warn);
   if(f.GetTypeName2()=="MateGroup")for(var sf=(IFeature)f.GetFirstSubFeature();sf!=null;sf=(IFeature)sf.GetNextSubFeature()){bool swarn=false;int se=sf.GetErrorCode2(out swarn);Console.WriteLine("MATE "+sf.Name+" error="+se+" warn="+swarn);}
  }
  d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();
  if(!d.Save3(1,ref e,ref w))throw new Exception("Trial save failed "+e);Console.WriteLine("SAVED e="+e+" w="+w);
  d.SaveBMP(Path.Combine(output,"assembly_trial.bmp"),1800,1400);
 }
}
