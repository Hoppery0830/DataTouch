using System;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;

public class MainUnitDelivery {
    static readonly string[] Keep = {
        "滑台支架_新增四个M3直连通孔", "ZTD滑台", "方块", "手指支架1", "yaw电机支架",
        "yaw电机法兰轴_重绘", "yaw电机圆盘_传感器六孔适配_20261014",
        "ZDT_X42_L23Motor.STEP", "HKVL-36  传感器装配体1"
    };
    static void Log(string value) { Console.WriteLine(value); Console.Out.Flush(); }
    public static void Run(string source, string target, string work) {
        ISldWorks sw;
        try { sw = (ISldWorks)Marshal.GetActiveObject("SldWorks.Application"); }
        catch { sw = (ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application")); }
        sw.Visible = true;
        sw.UserControl = true;
        int error = 0, warning = 0;
        var original = (IModelDoc2)sw.GetOpenDocumentByName(source);
        if (original == null) original = (IModelDoc2)sw.OpenDoc6(source, 2, 3, "", ref error, ref warning);
        if (original == null || error != 0) throw new Exception("Cannot open source " + error);
        var workingPath = Path.Combine(work, "DataTouch_主体筛选工作副本.SLDASM");
        var top = Path.Combine(target, "DataTouch_主体设备_SW2024.SLDASM");
        if (File.Exists(workingPath) || File.Exists(top)) throw new Exception("Output already exists");
        if (!original.Extension.SaveAs(workingPath, 0, 3, null, ref error, ref warning))
            throw new Exception("Cannot copy source " + error);
        var doc = (IModelDoc2)sw.OpenDoc6(workingPath, 2, 1, "", ref error, ref warning);
        if (doc == null || doc.GetPathName() != workingPath) throw new Exception("Cannot open working copy");
        sw.ActivateDoc3(doc.GetTitle(), false, 0, ref error);
        var assembly = (IAssemblyDoc)doc;
        assembly.ResolveAllLightWeightComponents(false);
        doc.ClearSelection2(true);
        int retained = 0, removed = 0;
        foreach (IComponent2 component in ((object[])assembly.GetComponents(true)).Cast<IComponent2>()) {
            string stem = Path.GetFileNameWithoutExtension(component.GetPathName());
            if (Keep.Any(name => stem.EndsWith(name + "_SW2024", StringComparison.OrdinalIgnoreCase))) {
                retained++;
                Log("KEEP " + component.Name2);
            } else {
                if (!component.Select4(true, null, false)) throw new Exception("Cannot select " + component.Name2);
                removed++;
            }
        }
        if (retained != 10 || removed != 17) throw new Exception("Unexpected source component count");
        if (!doc.Extension.DeleteSelection2(1)) throw new Exception("Cannot remove non-main components");
        doc.ClearSelection2(true);
        doc.ForceRebuild3(false);
        if (assembly.GetComponentCount(true) != 10) throw new Exception("Unexpected cleaned assembly count");
        Log("PRUNED");
        var options = (IAdvancedSaveAsOptions)doc.Extension.GetAdvancedSaveAsOptions(0);
        options.SaveAsPreviousVersion = 17000;
        options.SaveAllAsCopy = true;
        if (!doc.Extension.SaveAs3(top, 0, 3, null, options, ref error, ref warning))
            throw new Exception("SW2024 save failed " + error + " / " + warning);
        Log("TOP_SAVED " + error + " " + warning);
        int oldStep = sw.GetUserPreferenceIntegerValue(75);
        try {
            sw.SetUserPreferenceIntegerValue(75, 214);
            if (!doc.Extension.SaveAs(Path.Combine(Directory.GetParent(target).FullName, "DataTouch_主体设备_AP214.step"), 0, 1, null, ref error, ref warning))
                throw new Exception("STEP save failed " + error);
        } finally { sw.SetUserPreferenceIntegerValue(75, oldStep); }
        doc.ShowNamedView2("", 7);
        doc.ViewZoomtofit2();
        doc.GraphicsRedraw2();
        doc.SaveBMP(Path.Combine(work, "主体设备.bmp"), 1150, 1050);
        sw.CloseDoc(doc.GetTitle());
        Log("BUILD_DONE");
    }
}
