using System;using System.IO;using System.Collections.Generic;using System.Runtime.InteropServices;using System.Web.Script.Serialization;using SolidWorks.Interop.sldworks;
public class Handoff{
static void Log(string s){Console.WriteLine(s);Console.Out.Flush();}
public static void Run(string dest){Directory.CreateDirectory(dest);var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");int e=0,w=0;string src=@"D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114\整机_主板倒装_左下开关窗.SLDASM";
var d=(IModelDoc2)sw.GetOpenDocumentByName(src);if(d==null)d=(IModelDoc2)sw.OpenDoc6(src,2,1,"",ref e,ref w);if(d==null)throw new Exception("No assembly "+e);sw.ActivateDoc3(d.GetTitle(),false,0,ref e);var a=(IAssemblyDoc)d;a.ResolveAllLightWeightComponents(false);
var docs=new Dictionary<string,IModelDoc2>(StringComparer.OrdinalIgnoreCase);var rows=new List<object>();
foreach(var ob in (object[])a.GetComponents(false)){var c=(IComponent2)ob;var m=(IModelDoc2)c.GetModelDoc2();var parent=c.GetParent();var row=new Dictionary<string,object>();row["instance"]=c.Name2;row["source"]=c.GetPathName();row["parent"]=parent==null?"":parent.Name2;row["configuration"]=c.ReferencedConfiguration;row["suppression"]=c.GetSuppression2();row["hidden"]=c.IsHidden(false);row["transform"]=c.Transform2==null?null:c.Transform2.ArrayData;row["bounds_m"]=c.GetBox(false,false);row["loaded"]=m!=null;
if(m!=null){docs[m.GetPathName()]=m;row["doc_type"]=m.GetType();row["dirty"]=m.GetSaveFlag();if(m.GetType()==1){var bodies=(object[])((IPartDoc)m).GetBodies2(0,false);row["bodies"]=bodies==null?0:bodies.Length;var checks=new List<int>();if(bodies!=null)foreach(var bo in bodies)checks.Add(((IBody2)bo).Check2());row["body_checks"]=checks;}}rows.Add(row);}
File.WriteAllText(Path.Combine(dest,"current_components.json"),new JavaScriptSerializer().Serialize(rows));
// Preserve the current on-screen assembly state and edited referenced parts before packaging.
foreach(var kv in docs)if(kv.Value.GetType()==1&&kv.Value.GetSaveFlag()){if(!kv.Value.Save3(1,ref e,ref w))throw new Exception("Save part "+kv.Key+" "+e);Log("SAVED_DIRTY "+kv.Key);}
foreach(var kv in docs)if(kv.Value.GetType()==2&&kv.Value.GetSaveFlag()){if(!kv.Value.Save3(1,ref e,ref w))throw new Exception("Save subassembly "+kv.Key);Log("SAVED_DIRTY "+kv.Key);}
d.ClearSelection2(true);d.ForceRebuild3(false);if(!d.Save3(1,ref e,ref w))throw new Exception("Save main");Log("CURRENT_SNAPSHOT_SAVED");
var pg=(IPackAndGo)d.Extension.GetPackAndGo();pg.FlattenToSingleFolder=true;pg.IncludeDrawings=false;pg.IncludeSimulationResults=false;pg.SetSaveToName(true,Path.Combine(dest,"当前原生2025完整包.zip"));var status=(int[])d.Extension.SavePackAndGo((PackAndGo)pg);Log("PACK "+string.Join(",",status));foreach(int st in status)if(st!=0)throw new Exception("Pack error "+st);
Directory.CreateDirectory(Path.Combine(dest,"交换格式"));int step=sw.GetUserPreferenceIntegerValue(75);try{sw.SetUserPreferenceIntegerValue(75,214);if(!d.Extension.SaveAs(Path.Combine(dest,"交换格式","DataTouch_整机_主板倒装_AP214.step"),0,1,null,ref e,ref w))throw new Exception("STEP "+e);Log("STEP_ASSEMBLY_OK warning="+w);}finally{sw.SetUserPreferenceIntegerValue(75,step);}
d.ClearSelection2(true);d.SetUserPreferenceToggle(198,true);d.ShowNamedView2("",7);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dest,"整机等轴测.bmp"),1600,1400);d.ShowNamedView2("",5);d.ViewZoomtofit2();d.GraphicsRedraw2();d.SaveBMP(Path.Combine(dest,"整机俯视.bmp"),1400,1400);d.ShowNamedView2("",7);
Log("HARVEST_DONE components="+rows.Count+" docs="+docs.Count+" revision="+sw.RevisionNumber());
}
}
