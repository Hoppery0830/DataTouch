using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Web.Script.Serialization;
using SolidWorks.Interop.sldworks;

public class VerifyMainUnit {
    static void Log(string message) { Console.WriteLine(message); Console.Out.Flush(); }
    public static void Run(string dir, string sourceDir, string work) {
        ISldWorks sw;
        try { sw = (ISldWorks)Marshal.GetActiveObject("SldWorks.Application"); }
        catch { sw = (ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application")); }
        sw.Visible = true;
        var top = Path.Combine(dir, "DataTouch_主体设备_SW2024.SLDASM");
        if (!File.Exists(top)) { string staged=Path.Combine(work,"DataTouch_主体筛选工作副本.SLDASM"); var info=(object[])sw.VersionHistory(staged); Log("STAGE_VERSION "+info.Last()); var deps=(object[])sw.GetDocumentDependencies2(staged,false,false,false); Log("STAGE_REFS "+deps.Length/2); if (!info.Last().ToString().StartsWith("17000[") || deps.Length!=18) throw new Exception("Staged file is not the pruned 2024 assembly"); File.Copy(staged,top); } var original = (IModelDoc2)sw.GetOpenDocumentByName(Path.Combine(sourceDir, "整机_主板倒装_左下开关窗.SLDASM")); if (original != null && original.GetPathName() == Path.Combine(sourceDir, "整机_主板倒装_左下开关窗.SLDASM")) sw.CloseDoc(original.GetTitle()); var open = (object[])sw.GetDocuments();
        if (open != null) foreach (object entry in open) {
            try {
                var doc = (IModelDoc2)entry;
                string path = doc.GetPathName();
                if (Path.GetDirectoryName(path) == sourceDir && !doc.GetSaveFlag()) sw.CloseDoc(doc.GetTitle());
            } catch (COMException) {} catch (InvalidCastException) {}
        }
        foreach (string file in Directory.GetFiles(dir, "*.SLDASM")) {
            var deps = (object[])sw.GetDocumentDependencies2(file, false, false, false);
            if (deps == null) throw new Exception("Assembly has no references: " + file);
            var distinct = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            for (int i = 1; i < deps.Length; i += 2) {
                string old = deps[i].ToString();
                string local = Path.Combine(dir, Path.GetFileName(old));
                if (!File.Exists(local)) throw new Exception("Unpackaged reference " + old);
                if (!old.Equals(local, StringComparison.OrdinalIgnoreCase) && distinct.Add(old)) {
                    if (!sw.ReplaceReferencedDocument(file, old, local)) throw new Exception("Cannot redirect " + old);
                    Log("REDIRECT " + Path.GetFileName(file) + " -> " + Path.GetFileName(local));
                }
            }
        }
        int error = 0, warning = 0;
        var assembled = (IModelDoc2)sw.OpenDoc6(top, 2, 3, "", ref error, ref warning);
        Log("OPEN " + error + " " + warning);
        if (assembled == null || error != 0) throw new Exception("Cannot reopen delivery");
        var asm = (IAssemblyDoc)assembled;
        asm.ResolveAllLightWeightComponents(false);
        assembled.ForceRebuild3(false);
        if (asm.GetComponentCount(true) != 10) throw new Exception("Incorrect top component count");
        var rows = new List<object>();
        var files = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        int bodies = 0, mates = 0;
        for (var f = (IFeature)assembled.FirstFeature(); f != null; f = (IFeature)f.GetNextFeature()) {
            bool warn;
            if (f.GetErrorCode2(out warn) != 0) throw new Exception("Feature error " + f.Name);
            if (f.GetTypeName2() != "MateGroup") continue;
            for (var sub = (IFeature)f.GetFirstSubFeature(); sub != null; sub = (IFeature)sub.GetNextSubFeature()) {
                if (sub.GetErrorCode2(out warn) != 0) throw new Exception("Mate error " + sub.Name);
                mates++;
            }
        }
        foreach (IComponent2 c in ((object[])asm.GetComponents(false)).Cast<IComponent2>()) {
            var model = (IModelDoc2)c.GetModelDoc2();
            string path = c.GetPathName();
            if (model == null || Path.GetDirectoryName(path) != dir) throw new Exception("Unresolved/local reference required " + path);
            files.Add(path);
            if (model.GetType() == 1) {
                var bs = (object[])((IPartDoc)model).GetBodies2(0, false);
                if (bs != null) foreach (IBody2 body in bs.Cast<IBody2>()) {
                    if (body.Check2() != 0) throw new Exception("Invalid body " + c.Name2);
                    bodies++;
                }
            }
            rows.Add(new { instance = c.Name2, file = Path.GetFileName(path), top = c.GetParent() == null, configuration = c.ReferencedConfiguration, transform = c.Transform2.ArrayData });
        }
        if (rows.Count != 18 || files.Count != 15) throw new Exception("Incomplete sensor/subassembly references");
        File.WriteAllText(Path.Combine(work, "open_audit.json"), new JavaScriptSerializer().Serialize(rows));
        Log("REOPEN_OK top=10 total=18 unique=15 bodies=" + bodies + " mates=" + mates);
        sw.CloseDoc(assembled.GetTitle());
        int native = 0;
        foreach (var f in Directory.GetFiles(dir).Where(f => !Path.GetFileName(f).StartsWith("~$") && (f.EndsWith(".SLDPRT", StringComparison.OrdinalIgnoreCase) || f.EndsWith(".SLDASM", StringComparison.OrdinalIgnoreCase)))) {
            var versions = (object[])sw.VersionHistory(f);
            if (versions == null || !versions.Last().ToString().StartsWith("17000[")) throw new Exception("Wrong format " + f);
            native++;
        }
        if (native != 16) throw new Exception("Unexpected native count " + native);
        Log("ALL_16_NATIVE_FILES_SW2024");
        Log("VERIFY_DONE");
    }
}
