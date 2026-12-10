using System;using System.IO;using System.Collections.Generic;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class CompactCheck {
 class Item {public string name; public bool fresh; public IBody2 body; public double[] bounds;}
 static void Log(string s){Console.WriteLine(s);Console.Out.Flush();}
 public static void Run(string dir){var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;string ap=Path.Combine(dir,"整机_主板盒48mm_M3打印螺纹.SLDASM");var d=(IModelDoc2)sw.GetOpenDocumentByName(ap);if(d==null)d=(IModelDoc2)sw.OpenDoc6(ap,2,1,"",ref e,ref w);sw.ActivateDoc3(d.GetTitle(),false,0,ref e);var a=(IAssemblyDoc)d;a.ResolveAllLightWeightComponents(false);d.ForceRebuild3(false);d.ClearSelection2(true);var items=new List<Item>();var comps=(object[])a.GetComponents(false);int checkedBodies=0;
 foreach(var ob in comps){var c=(IComponent2)ob;var m=(IModelDoc2)c.GetModelDoc2();if(m==null||m.GetType()!=1)continue;bool fresh=c.Name2.StartsWith("补光灯")||(c.GetPathName().StartsWith(dir,StringComparison.OrdinalIgnoreCase)||c.GetPathName().Contains("紧凑布局_215x215_20261023"))||c.Name2.StartsWith("主板盒_")||c.Name2.StartsWith("PCBv3_1")||c.Name2.StartsWith("U1_U5")||c.Name2.StartsWith("接口及插头")||c.Name2.StartsWith("JSL60");var bs=(object[])((IPartDoc)m).GetBodies2(0,false);if(bs==null)continue;foreach(var bo in bs){var body=(IBody2)bo;if(fresh){int valid=body.Check2();Log("VALID "+c.Name2+" "+valid);if(valid!=0)throw new Exception("Invalid body");checkedBodies++;}var copy=(IBody2)body.Copy();copy.ApplyTransform(c.Transform2);items.Add(new Item{name=c.Name2,fresh=fresh,body=copy,bounds=(double[])copy.GetBodyBox()});}}
 int candidates=0,collisions=0,failed=0;double totalVolume=0;
 for(int i=0;i<items.Count;i++)for(int j=i+1;j<items.Count;j++){var p=items[i];var q=items[j];if(!p.fresh&&!q.fresh)continue;bool overlap=true;for(int k=0;k<3;k++)if(Math.Min(p.bounds[k+3],q.bounds[k+3])-Math.Max(p.bounds[k],q.bounds[k])<1e-7)overlap=false;if(!overlap)continue;candidates++;int code=0;try{var b1=(IBody2)p.body.Copy();var b2=(IBody2)q.body.Copy();var result=(object[])b1.Operations2(15901,b2,out code);double vol=0;if(result!=null)foreach(var rb in result){var mp=(double[])((IBody2)rb).GetMassProperties(1);vol+=mp[3]*1e9;}if(vol>.01){collisions++;totalVolume+=vol;Log("INTERFERENCE "+p.name+" / "+q.name+" MM3="+vol);}else Log("CLEAR "+p.name+" / "+q.name+" code="+code);}catch(Exception ex){failed++;Log("BOOLEAN_FAILED "+p.name+" / "+q.name+" "+ex.Message);}}
 Log("RESULT validBodies="+checkedBodies+" candidates="+candidates+" collisions="+collisions+" failed="+failed+" total_mm3="+totalVolume);
 foreach(var ob in (object[])a.GetComponents(true)){var c=(IComponent2)ob;var box=(double[])c.GetBox(false,false);if(box==null)continue;Log("BOUNDS "+c.Name2+" "+string.Join(",",box));if(box[0]<-.160501||box[3]>.054501||box[2]<-.107501||box[5]>.107501)Log("OUTSIDE_BASE "+c.Name2);}
 d.ClearSelection2(true);d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dir,"紧凑整机_等轴测.bmp"),1600,1400);d.ShowNamedView2("",5);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dir,"紧凑整机_俯视.bmp"),1400,1400);d.ShowNamedView2("",3);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dir,"紧凑整机_后视.bmp"),1400,1400);d.ShowNamedView2("",7);d.Save3(1,ref e,ref w);Log("CHECK_FINISHED");}}






