using System;using System.IO;using System.Collections.Generic;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class CheckDisk1 {
 class Hole {public double[] p;public double r;}
 static List<Hole> Holes(IPartDoc part,MathTransform t,IMathUtility math,bool sensor){
 var list=new List<Hole>();foreach(var bo in (object[])part.GetBodies2(0,false))foreach(var fo in (object[])((IBody2)bo).GetFaces()){
 var surf=(ISurface)((IFace2)fo).GetSurface();if(!surf.IsCylinder())continue;var c=(double[])surf.CylinderParams;
 if(Math.Abs(c[5])<.99||c[6]>.002||c[6]<.0012)continue;if(sensor&&(Math.Abs(c[2])>1e-7||Math.Abs(c[6]-.00125)>1e-7))continue;
 var p=(MathPoint)math.CreatePoint(new double[]{c[0],c[1],c[2]});if(t!=null)p=(MathPoint)p.MultiplyTransform(t);var coords=(double[])p.ArrayData;
 bool dup=false;foreach(var h in list)if(Math.Abs(h.p[0]-coords[0])+Math.Abs(h.p[2]-coords[2])<1e-7&&Math.Abs(h.r-c[6])<1e-7)dup=true;
 if(!dup)list.Add(new Hole{p=coords,r=c[6]});
 }return list;}
 static void Compare(string name,List<Hole> source,List<Hole> target){Console.WriteLine(name+" source_count="+source.Count+" candidate_count="+target.Count);var used=new HashSet<int>();double max=0;foreach(var h in source){double best=1e10;int index=-1;for(int i=0;i<target.Count;i++){double dx=h.p[0]-target[i].p[0],dz=h.p[2]-target[i].p[2],dist=Math.Sqrt(dx*dx+dz*dz);if(dist<best){best=dist;index=i;}}used.Add(index);max=Math.Max(max,best);Console.WriteLine(name+" offset_mm="+(best*1000).ToString("F6")+" target_diameter_mm="+(target[index].r*2000).ToString("F3"));}Console.WriteLine(name+" UNIQUE="+used.Count+" MAX_MM="+max*1000);}
 public static void Run(string assembly,string disk){
 var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;var ad=(IModelDoc2)sw.GetOpenDocumentByName(Path.GetFullPath(assembly));if(ad==null)ad=(IModelDoc2)sw.OpenDoc6(assembly,2,3,"",ref e,ref w);var a=(IAssemblyDoc)ad;
 IComponent2 diskComp=null,flange=null,sensor=null;
 foreach(var ob in (object[])a.GetComponents(false)){var c=(IComponent2)ob;string n=Path.GetFileName(c.GetPathName());if(n.Contains("\u5706\u76d8"))diskComp=c;if(n.Contains("\u6cd5\u5170\u8f74_"))flange=c;if(n.Contains("\u5f39\u6027\u4f53"))sensor=c;}
 if(diskComp==null||flange==null||sensor==null)throw new Exception("Missing reference component");
 var dd=(IModelDoc2)sw.OpenDoc6(disk,1,3,"",ref e,ref w);if(dd==null)throw new Exception("Open disk failed "+e);Console.WriteLine("INSPECTED="+dd.GetPathName());
 var mu=(IMathUtility)sw.GetMathUtility();var dh=Holes((IPartDoc)dd,diskComp.Transform2,mu,false);var sh=Holes((IPartDoc)sensor.GetModelDoc2(),sensor.Transform2,mu,true);var fh=Holes((IPartDoc)flange.GetModelDoc2(),flange.Transform2,mu,false);
 foreach(var h in dh)Console.WriteLine("DISK_HOLE_WORLD="+string.Join(",",h.p)+" diameter="+h.r*2000);
 Compare("SENSOR",sh,dh);Compare("FLANGE",fh,dh);
 foreach(var bo in (object[])((IPartDoc)dd).GetBodies2(0,false)){var b=(IBody2)bo;Console.WriteLine("DISK_BOX="+string.Join(",",(double[])b.GetBodyBox()));Console.WriteLine("BODY_CHECK="+b.Check2());}
 sw.ActivateDoc3(ad.GetTitle(),false,0,ref e);
 }
}
