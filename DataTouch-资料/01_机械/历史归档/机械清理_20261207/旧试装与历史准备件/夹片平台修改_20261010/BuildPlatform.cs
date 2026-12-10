using System;
using System.IO;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;

public class BuildPlatform {
 static IModelDoc2 d;
 static IFeature plane;
 static IFeature LastFeature() {
  IFeature f=(IFeature)d.FirstFeature(), last=f;
  while(f!=null){last=f;f=(IFeature)f.GetNextFeature();} return last;
 }
 static void StartSketch() {
  d.ClearSelection2(true); plane.Select2(false,0); d.SketchManager.InsertSketch(true);
 }
 static IFeature FinishSketch(string name) {
  d.SketchManager.InsertSketch(true); var f=LastFeature(); f.Name=name; d.ClearSelection2(true);f.Select2(false,0);return f;
 }
 static void Polygon(double[,] mm) {
  int n=mm.GetLength(0);
  for(int i=0;i<n;i++){int j=(i+1)%n;d.SketchManager.CreateLine(mm[i,0]/1000,mm[i,1]/1000,0,mm[j,0]/1000,mm[j,1]/1000,0);}
 }
 static void Boss(string name,double height) {
  var f=d.FeatureManager.FeatureExtrusion2(true,false,false,0,0,height/1000,0,false,false,false,false,0,0,false,false,false,false,true,true,true,0,0,false);
  if(f==null)throw new Exception("Failed boss "+name); f.Name=name;
 }
 public static void Run(string copyPath,string outputDir) {
  var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application"); int e=0,w=0;
  d=(IModelDoc2)sw.OpenDoc6(copyPath,1,1,"",ref e,ref w);
  if(d==null)throw new Exception("Open copy failed "+e);
  sw.ActivateDoc3(d.GetTitle(),false,0,ref e);
  for(var f=(IFeature)d.FirstFeature();f!=null;f=(IFeature)f.GetNextFeature()){
   if(plane==null && f.GetTypeName2()=="RefPlane")plane=f;
   if(f.Name.StartsWith("R10_"))throw new Exception("Already modified");
  }
  // Inner C-shaped support: 44 mm outside, 38 mm cavity, 16 mm outlet.
  StartSketch();Polygon(new double[,]{{-22,-22},{22,-22},{22,-8},{19,-8},{19,-19},{-19,-19},{-19,19},{19,19},{19,8},{22,8},{22,22},{-22,22}});
  FinishSketch("R10_Inner44_Cavity38_Outlet16");Boss("R10_InnerWall_Top27",27);
  // Continuous raised clamping platform, separated from the sensor by cavity.
  StartSketch();Polygon(new double[,]{{-50,-50},{50,-50},{50,-8},{22,-8},{22,-22},{-22,-22},{-22,22},{22,22},{22,8},{50,8},{50,50},{-50,50}});
  FinishSketch("R10_Platform100_Inner44_Outlet16");Boss("R10_ClampPlatform_Top27",27);
  // Keep a 6 mm floor below the open hose outlet.
  StartSketch();Polygon(new double[,]{{19,-8},{50,-8},{50,8},{19,8}});
  FinishSketch("R10_HoseFloor31x16");Boss("R10_HoseFloor_T6",6);
  // Four blind M3 tap-drill holes: 2.5 mm diameter, 8 mm depth from top.
  StartSketch();foreach(int sx in new int[]{-1,1})foreach(int sy in new int[]{-1,1})
   d.SketchManager.CreateCircleByRadius(sx*.038,sy*.036,0,.00125);
  FinishSketch("R10_4x_M3_TapDrill_D2p5_Centres76x72");
  var cut=d.FeatureManager.FeatureCut3(true,false,false,0,0,.008,0,false,false,false,false,0,0,false,false,false,false,false,true,true,false,false,false,3,.027,false);
  if(cut==null)throw new Exception("M3 hole cut failed");cut.Name="R10_4x_M3_TapDrill_Blind8_FromTop27";
  d.ClearSelection2(true);d.ForceRebuild3(false);
  var bodies=(object[])((IPartDoc)d).GetBodies2(0,false);
  Console.WriteLine("BODIES="+bodies.Length);
  foreach(var ob in bodies){var b=(IBody2)ob;Console.WriteLine("BOX="+string.Join(",",(double[])b.GetBodyBox()));Console.WriteLine("CHECK="+b.Check2());Console.WriteLine("MASS="+string.Join(",",(double[])b.GetMassProperties(1000)));}
  // Hide the user's reference sketch in the derivative only.
  foreach(var fob in new string[]{"\u8349\u56fe1"}){var rf=(IFeature)((IPartDoc)d).FeatureByName(fob);if(rf!=null){d.ClearSelection2(true);rf.Select2(false,0);d.BlankSketch();}}
  d.ClearSelection2(true); d.ShowNamedView2("",7);d.ViewZoomtofit2();
  bool saved=d.Save3(1,ref e,ref w);Console.WriteLine("SAVE="+saved+" e="+e+" w="+w);if(!saved)throw new Exception("Save failed");
  string step=Path.Combine(outputDir,"HKVL36_ClampPlatform_100x100.step");
  Console.WriteLine("STEP="+d.Extension.SaveAs(step,0,1,null,ref e,ref w)+" e="+e+" w="+w);
  Console.WriteLine("BMP="+d.SaveBMP(Path.Combine(outputDir,"platform_isometric.bmp"),1600,1200));
  d.ShowNamedView2("",1);d.ViewZoomtofit2();Console.WriteLine("TOPBMP="+d.SaveBMP(Path.Combine(outputDir,"platform_top.bmp"),1600,1200));
  d.ShowNamedView2("",7);d.ViewZoomtofit2();
 }
}

