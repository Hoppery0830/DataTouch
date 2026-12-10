using System;using System.IO;using System.Collections.Generic;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class FitDisk {
 static IModelDoc2 d;static IFeature plane;
 static void Sketch(List<double[]> points,double radius,string name){
 d.ClearSelection2(true);plane.Select2(false,0);d.SketchManager.InsertSketch(true);d.SketchManager.AddToDB=true;
 foreach(var p in points)d.SketchManager.CreateCircleByRadius(p[0],p[1],0,radius);
 d.SketchManager.AddToDB=false;d.SketchManager.InsertSketch(true);IFeature last=null;for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())last=f;last.Name=name;d.ClearSelection2(true);last.Select2(false,0);
 }
 static void Cut(string name,double start,double depth){var f=d.FeatureManager.FeatureCut3(true,false,false,0,0,depth,0,false,false,false,false,0,0,false,false,false,false,false,true,true,false,false,false,3,start,false);if(f==null)throw new Exception("Cut failed "+name);f.Name=name;}
 public static void Run(string asmPath,string source,string target,string asmTarget,string output){
 var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;if(File.Exists(target)||File.Exists(asmTarget))throw new Exception("Output exists");
 var original=(IModelDoc2)sw.GetOpenDocumentByName(Path.GetFullPath(asmPath));if(original==null)throw new Exception("Source assembly not open");var assembly=(IAssemblyDoc)original;
 IComponent2 old=null,sensor=null;foreach(var ob in (object[])assembly.GetComponents(false)){var c=(IComponent2)ob;string p=Path.GetFileName(c.GetPathName());if(p.Contains("\u5706\u76d8"))old=c;if(p.Contains("\u5f39\u6027\u4f53"))sensor=c;}
 if(old==null||sensor==null)throw new Exception("Missing components");var oldMatrix=(double[])old.Transform2.ArrayData;var math=(IMathUtility)sw.GetMathUtility();var inv=(MathTransform)old.Transform2.Inverse();var points=new List<double[]>();
 foreach(var bo in (object[])((IPartDoc)sensor.GetModelDoc2()).GetBodies2(0,false))foreach(var fo in (object[])((IBody2)bo).GetFaces()){
 var surf=(ISurface)((IFace2)fo).GetSurface();if(!surf.IsCylinder())continue;var cp=(double[])surf.CylinderParams;
 if(Math.Abs(cp[5])<.99||Math.Abs(cp[2])>1e-7||Math.Abs(cp[6]-.00125)>1e-7)continue;
 var mp=(MathPoint)math.CreatePoint(new double[]{cp[0],cp[1],cp[2]});mp=(MathPoint)mp.MultiplyTransform(sensor.Transform2);mp=(MathPoint)mp.MultiplyTransform(inv);var xyz=(double[])mp.ArrayData;points.Add(xyz);Console.WriteLine("HOLE_LOCAL="+string.Join(",",xyz));
 }if(points.Count!=6)throw new Exception("Expected six bottom holes");
 var src=(IModelDoc2)sw.OpenDoc6(source,1,3,"",ref e,ref w);if(!src.Extension.SaveAs(target,0,3,null,ref e,ref w))throw new Exception("Disk copy failed");
 d=(IModelDoc2)sw.OpenDoc6(target,1,1,"",ref e,ref w);sw.ActivateDoc3(d.GetTitle(),false,0,ref e);
 foreach(string n in new string[]{"Counterbore_Depth3p2_FlangeSide","Outer_Clearance_THROUGH"}){var f=(IFeature)((IPartDoc)d).FeatureByName(n);if(f==null)throw new Exception("Old feature missing "+n);d.ClearSelection2(true);f.Select2(false,0);if(!d.EditSuppress2())throw new Exception("Suppress failed "+n);}
 for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())if(f.GetTypeName2()=="RefPlane"){plane=f;break;}
 Sketch(points,.0017,"Fit14_SensorBottom_6x_D3p4");Cut("Fit14_SensorBottom_6x_Through",.006,.006);
 Sketch(points,.0031,"Fit14_Counterbores_6x_D6p2");Cut("Fit14_Counterbores_Depth3p2_Bottom",.0032,.0032);
 d.ClearSelection2(true);d.ForceRebuild3(false);var bodies=(object[])((IPartDoc)d).GetBodies2(0,false);if(bodies.Length!=1)throw new Exception("Solid count mismatch");Console.WriteLine("BODY_CHECK="+((IBody2)bodies[0]).Check2());
 d.ShowNamedView2("",7);d.ViewZoomtofit2();if(!d.Save3(1,ref e,ref w))throw new Exception("Disk save failed");Console.WriteLine("DISK_SAVED e="+e+" w="+w);Console.WriteLine("STEP="+d.Extension.SaveAs(Path.Combine(output,"yaw_disk_sensor_matched.step"),0,1,null,ref e,ref w));d.SaveBMP(Path.Combine(output,"matched_disk.bmp"),1400,1100);
 if(!original.Extension.SaveAs(asmTarget,0,3,null,ref e,ref w))throw new Exception("Assembly copy failed");
 var final=(IModelDoc2)sw.OpenDoc6(asmTarget,2,1,"",ref e,ref w);sw.ActivateDoc3(final.GetTitle(),false,0,ref e);var fa=(IAssemblyDoc)final;IComponent2 oc=null;foreach(var ob in (object[])fa.GetComponents(true)){var c=(IComponent2)ob;if(Path.GetFileName(c.GetPathName()).Contains("\u5706\u76d8"))oc=c;}
 final.ClearSelection2(true);oc.Select4(false,null,false);if(!fa.ReplaceComponents2(Path.GetFullPath(target),"",false,0,true))throw new Exception("Replace failed");final.ClearSelection2(true);final.ForceRebuild3(false);
 foreach(var ob in (object[])fa.GetComponents(true)){var c=(IComponent2)ob;if(Path.GetFullPath(c.GetPathName())!=Path.GetFullPath(target))continue;var nm=(double[])c.Transform2.ArrayData;double delta=0;for(int i=0;i<16;i++)delta=Math.Max(delta,Math.Abs(nm[i]-oldMatrix[i]));Console.WriteLine("TRANSFORM_DELTA="+delta);if(delta>1e-8)throw new Exception("Component moved");}
 for(var f=(IFeature)final.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())if(f.GetTypeName2()=="MateGroup")for(var sub=(IFeature)f.GetFirstSubFeature();sub!=null;sub=(IFeature)sub.GetNextSubFeature()){bool warn=false;int err=sub.GetErrorCode2(out warn);if(err!=0||warn)throw new Exception("Mate failed "+sub.Name+" "+err);}
 final.ShowNamedView2("",7);final.ViewZoomtofit2();if(!final.Save3(1,ref e,ref w))throw new Exception("Assembly save failed");Console.WriteLine("ASSEMBLY_SAVED e="+e+" w="+w);
 }
}
