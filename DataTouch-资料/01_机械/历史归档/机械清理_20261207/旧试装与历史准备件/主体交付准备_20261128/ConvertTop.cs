using System;
using System.IO;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;

public class ConvertTop {
    public static void Run(string work, string target) {
        var sw = (ISldWorks)Marshal.GetActiveObject("SldWorks.Application");
        string stage = Path.Combine(work, "DataTouch_主体筛选工作副本.SLDASM");
        string converted = Path.Combine(work, "清理基准后转换");
        string topName = "DataTouch_主体设备_SW2024.SLDASM";
        string oldTop = Path.Combine(target, topName);
        var opened = (IModelDoc2)sw.GetOpenDocumentByName(oldTop);
        if (opened != null) sw.CloseDoc(opened.GetTitle());
        if (File.Exists(oldTop)) File.Move(oldTop, Path.Combine(work, "初次转换_带悬空基准.SLDASM"));
        Directory.CreateDirectory(converted);
        int error = 0, warning = 0;
        var doc = (IModelDoc2)sw.OpenDoc6(stage, 2, 3, "", ref error, ref warning);
        if (doc == null) throw new Exception("Cannot open pruned copy " + error);
        sw.ActivateDoc3(doc.GetTitle(), false, 0, ref error);
        doc.ClearSelection2(true);
        doc.ForceRebuild3(false);
        var stalePlanes = new List<IFeature>();
        for (var feature = (IFeature)doc.FirstFeature(); feature != null; feature = (IFeature)feature.GetNextFeature()) {
            bool warn;
            int code = feature.GetErrorCode2(out warn);
            if (code == 0) continue;
            Console.WriteLine("FEATURE " + feature.Name + " " + feature.GetTypeName2() + " " + code);
            if (feature.GetTypeName2() != "RefPlane") throw new Exception("Unexpected feature error " + feature.Name);
            stalePlanes.Add(feature);
        }
        foreach (var plane in stalePlanes)
            if (!plane.Select2(true, 0)) throw new Exception("Cannot select obsolete plane");
        if (stalePlanes.Count != 0 && !doc.Extension.DeleteSelection2(1))
            throw new Exception("Cannot remove obsolete reference planes");
        doc.ClearSelection2(true);
        doc.ForceRebuild3(false);
        var op = (IAdvancedSaveAsOptions)doc.Extension.GetAdvancedSaveAsOptions(7);
        op.SaveAllAsCopy = true;
        op.SaveAsPreviousVersion = 17000;
        op.SetPrefixSuffixToAll("", "");
        object ids, names, paths;
        op.GetItemsNameAndPath(out ids, out names, out paths);
        var ns = (string[])names;
        var ps = (string[])paths;
        for (int i = 0; i < ns.Length; i++) {
            if (ns[i].Equals(Path.GetFileName(stage), StringComparison.OrdinalIgnoreCase)) ns[i] = topName;
            ps[i] = converted;
            Console.WriteLine("ITEM " + ns[i]); Console.Out.Flush();
        }
        int modify = op.ModifyItemsNameAndPath(ids, ns, ps);
        if (modify != 0) throw new Exception("Cannot set destinations " + modify);
        var convertedTop = Path.Combine(converted, topName);
        if (!doc.Extension.SaveAs3(convertedTop, 0, 3, null, op, ref error, ref warning))
            throw new Exception("Cannot convert " + error + " / " + warning);
        if (!File.Exists(convertedTop)) throw new Exception("No converted output");
        File.Copy(convertedTop, Path.Combine(target, topName));
        sw.CloseDoc(doc.GetTitle());
        Console.WriteLine("CONVERT_DONE");
    }
}
