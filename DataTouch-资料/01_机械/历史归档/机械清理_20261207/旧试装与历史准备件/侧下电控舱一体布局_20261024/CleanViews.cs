using System;using System.IO;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;using SolidWorks.Interop.swconst;
public class CleanViews { public static void Run(string dir){var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");var d=(IModelDoc2)sw.GetOpenDocumentByName(Path.Combine(dir,"整机_215底板_侧下电控舱.SLDASM"));int e=0,w=0;sw.ActivateDoc3(d.GetTitle(),false,0,ref e);d.ClearSelection2(true);d.SetUserPreferenceToggle((int)swUserPreferenceToggle_e.swDisplayAnnotations,false);d.SetUserPreferenceToggle((int)swUserPreferenceToggle_e.swViewDisplayHideAllTypes,true);int[] ids={7,5,3};string[] names={"等轴测","俯视","后视"};for(int i=0;i<3;i++){d.ShowNamedView2("",ids[i]);d.ViewZoomtofit2();d.GraphicsRedraw2();Console.WriteLine(d.SaveBMP(Path.Combine(dir,"紧凑整机_"+names[i]+".bmp"),1600,1400));}d.ShowNamedView2("",7);Console.WriteLine(d.Save3(1,ref e,ref w));}}



