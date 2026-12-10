using System;using System.IO;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class FinishTrial {
 public static void Run(string target,string replacement,string output){
 var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;
 var d=(IModelDoc2)sw.GetOpenDocumentByName(Path.GetFullPath(target));if(d==null)throw new Exception("Trial not open");sw.ActivateDoc3(d.GetTitle(),false,0,ref e);
 var a=(IAssemblyDoc)d;a.ResolveAllLightWeightComponents(false);IComponent2 current=null;
 foreach(var ob in (object[])a.GetComponents(true)){var c=(IComponent2)ob;if(Path.GetFullPath(c.GetPathName()).Equals(Path.GetFullPath(replacement),StringComparison.OrdinalIgnoreCase))current=c;}
 if(current==null)throw new Exception("Replacement not found");
 double[] expected={-.994848294417508,5.88887699424039e-17,-.101374903672338,-.101374903672338,-1.0296348281819e-17,.994848294417508,5.75416010222993e-17,1,1.62131479071899e-17,-.0529499998014598,.1005,.0000500000202535238,1,0,0,0};
 var mat=(double[])current.Transform2.ArrayData;double delta=0;for(int i=0;i<16;i++)delta=Math.Max(delta,Math.Abs(expected[i]-mat[i]));Console.WriteLine("TRANSFORM_DELTA="+delta);if(delta>1e-8)throw new Exception("Placement changed");
 d.ClearSelection2(true);d.ForceRebuild3(false);
 for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature()){
 bool warn=false;int error=f.GetErrorCode2(out warn);if(error!=0||warn)Console.WriteLine("FEATURE_STATUS "+f.Name+" error="+error+" warn="+warn);
 if(f.GetTypeName2()=="MateGroup")for(var sf=(IFeature)f.GetFirstSubFeature();sf!=null;sf=(IFeature)sf.GetNextSubFeature()){bool mw=false;int me=sf.GetErrorCode2(out mw);Console.WriteLine("MATE "+sf.Name+" error="+me+" warn="+mw);}
 }
 var part=(IPartDoc)current.GetModelDoc2();var baseBody=(IBody2)((IBody2)((object[])part.GetBodies2(0,false))[0]).Copy();baseBody.ApplyTransform(current.Transform2);var bb=(double[])baseBody.GetBodyBox();int checks=0,missing=0;
 foreach(var ob in (object[])a.GetComponents(false)){var c=(IComponent2)ob;if(c.Name2==current.Name2)continue;var p=c.GetModelDoc2() as IPartDoc;if(p==null){if(c.GetPathName().EndsWith(".SLDPRT",StringComparison.OrdinalIgnoreCase)){missing++;Console.WriteLine("UNAVAILABLE "+c.Name2);}continue;}
 var bodies=p.GetBodies2(0,false) as object[];if(bodies==null)continue;double volume=0;int tested=0;
 foreach(var bo in bodies){var b=(IBody2)((IBody2)bo).Copy();b.ApplyTransform(c.Transform2);var box=(double[])b.GetBodyBox();bool overlaps=true;for(int j=0;j<3;j++)if(Math.Min(bb[j+3],box[j+3])-Math.Max(bb[j],box[j])<1e-8)overlaps=false;if(!overlaps)continue;tested++;checks++;int err=0;var result=((IBody2)baseBody.Copy()).Operations2(15901,b,out err) as object[];if(err!=0)Console.WriteLine("BOOLEAN_CODE "+c.Name2+"="+err);if(result!=null)foreach(var rb in result)volume+=((double[])((IBody2)rb).GetMassProperties(1000))[3]*1e9;}
 Console.WriteLine("INTERFERENCE "+c.Name2+" volume_mm3="+volume+" bodies_tested="+tested);
 }
 Console.WriteLine("BOOLEAN_CHECKS="+checks+" UNAVAILABLE_PARTS="+missing);
 d.ClearSelection2(true);d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();if(!d.Save3(1,ref e,ref w))throw new Exception("Save failed "+e);Console.WriteLine("SAVED e="+e+" w="+w);d.SaveBMP(Path.Combine(output,"assembly_trial.bmp"),1800,1400);
 }
}

