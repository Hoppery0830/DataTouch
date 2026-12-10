using System;using System.IO;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class Modify14 {
 public static void Run(string source,string target,string disk,string plate,string output){
 var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;if(File.Exists(target)||File.Exists(plate))throw new Exception("Output already exists");
 var orig=(IModelDoc2)sw.GetOpenDocumentByName(Path.GetFullPath(source));if(orig==null)orig=(IModelDoc2)sw.OpenDoc6(source,2,3,"",ref e,ref w);
 if(!orig.Extension.SaveAs(target,0,3,null,ref e,ref w))throw new Exception("Copy failed "+e);
 var d=(IModelDoc2)sw.OpenDoc6(target,2,1,"",ref e,ref w);sw.ActivateDoc3(d.GetTitle(),false,0,ref e);var a=(IAssemblyDoc)d;
 IComponent2 old=null;double[] floorBox=null;
 foreach(var ob in (object[])a.GetComponents(true)){var c=(IComponent2)ob;if(c.GetPathName().Contains("_V2.SLDPRT"))old=c;if(c.Name2.StartsWith("30mm"))floorBox=(double[])c.GetBox(false,false);}
 if(old==null||floorBox==null)throw new Exception("Missing source components");var oldTransform=(double[])old.Transform2.ArrayData;
 d.ClearSelection2(true);old.Select4(false,null,false);if(!a.ReplaceComponents2(Path.GetFullPath(disk),"",false,0,true))throw new Exception("Replace failed");
 IComponent2 newDisk=null;foreach(var ob in (object[])a.GetComponents(true)){var c=(IComponent2)ob;if(Path.GetFullPath(c.GetPathName()).Equals(Path.GetFullPath(disk),StringComparison.OrdinalIgnoreCase))newDisk=c;}
 if(newDisk==null)throw new Exception("Disk missing");var tx=(double[])newDisk.Transform2.ArrayData;double diff=0;for(int i=0;i<16;i++)diff=Math.Max(diff,Math.Abs(tx[i]-oldTransform[i]));Console.WriteLine("DISK_TRANSFORM_DELTA="+diff);
 var pd=(IModelDoc2)sw.NewPart();if(pd==null)throw new Exception("Part template missing");IFeature plane=null;for(var f=(IFeature)pd.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())if(f.GetTypeName2()=="RefPlane"){plane=f;break;}
 pd.ClearSelection2(true);plane.Select2(false,0);pd.SketchManager.InsertSketch(true);pd.SketchManager.AddToDB=true;pd.SketchManager.CreateCornerRectangle(-.15,-.15,0,.15,.15,0);pd.SketchManager.AddToDB=false;pd.SketchManager.InsertSketch(true);
 IFeature last=null;for(var f=(IFeature)pd.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature())last=f;last.Name="Plate_300x300";pd.ClearSelection2(true);last.Select2(false,0);
 var extr=pd.FeatureManager.FeatureExtrusion2(true,false,false,0,0,.008,0,false,false,false,false,0,0,false,false,false,false,true,true,true,0,0,false);if(extr==null)throw new Exception("Plate extrusion failed");extr.Name="Thickness_8mm";
 pd.ClearSelection2(true);if(!pd.Extension.SaveAs(plate,0,1,null,ref e,ref w))throw new Exception("Plate save failed "+e);
 Console.WriteLine("PLATE_BOX="+string.Join(",",(double[])((IBody2)((object[])((IPartDoc)pd).GetBodies2(0,false))[0]).GetBodyBox()));
 sw.ActivateDoc3(d.GetTitle(),false,0,ref e);var pc=(IComponent2)a.AddComponent5(Path.GetFullPath(plate),0,"",false,"",0,0,0);if(pc==null)throw new Exception("Plate insert failed");
 double cx=(floorBox[0]+floorBox[3])/2,cz=(floorBox[2]+floorBox[5])/2,floor=floorBox[1];var mu=(IMathUtility)sw.GetMathUtility();pc.Transform2=(MathTransform)mu.CreateTransform(new double[]{1,0,0,0,0,1,0,-1,0,cx,floor,cz,1,0,0,0});d.ClearSelection2(true);pc.Select4(false,null,false);a.FixComponent();d.ClearSelection2(true);d.ForceRebuild3(false);
 Console.WriteLine("PLATE_WORLD_BOX="+string.Join(",",(double[])pc.GetBox(false,false)));Console.WriteLine("PLATE_FIXED="+pc.IsFixed());
 for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature()){bool warn=false;int err=f.GetErrorCode2(out warn);if(err!=0||warn)Console.WriteLine("FEATURE_STATUS "+f.Name+" error="+err+" warning="+warn);if(f.GetTypeName2()=="MateGroup")for(var sub=(IFeature)f.GetFirstSubFeature();sub!=null;sub=(IFeature)sub.GetNextSubFeature()){bool mw=false;int me=sub.GetErrorCode2(out mw);Console.WriteLine("MATE "+sub.Name+" error="+me+" warning="+mw);}}
 d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();if(!d.Save3(1,ref e,ref w))throw new Exception("Assembly save failed "+e);Console.WriteLine("ASSEMBLY_SAVED e="+e+" w="+w);d.SaveBMP(Path.Combine(output,"assembly_disk_baseplate.bmp"),1800,1400);
 }
}
