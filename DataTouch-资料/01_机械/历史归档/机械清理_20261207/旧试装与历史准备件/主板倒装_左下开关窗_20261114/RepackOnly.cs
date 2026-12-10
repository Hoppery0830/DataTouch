using System;using System.IO;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;
public class RepackOnly{public static void Run(string dir){var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");var d=(IModelDoc2)sw.GetOpenDocumentByName(Path.Combine(dir,"整机_主板倒装_左下开关窗.SLDASM"));var p=(IPackAndGo)d.Extension.GetPackAndGo();p.FlattenToSingleFolder=true;p.IncludeDrawings=false;p.IncludeSimulationResults=false;p.SetSaveToName(true,Path.Combine(dir,"整机完整打包.zip"));Console.WriteLine(string.Join(",",(int[])d.Extension.SavePackAndGo((PackAndGo)p)));}}







