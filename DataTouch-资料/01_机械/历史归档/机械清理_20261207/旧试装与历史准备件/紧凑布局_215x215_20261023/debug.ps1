Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll' -TypeDefinition 'using System;using System.Runtime.InteropServices;using SolidWorks.Interop.sldworks;public class DebugSW {public static void Run(){var sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");var d=(IModelDoc2)sw.IActiveDoc2;Console.WriteLine(d.GetTitle());foreach(var b in (object[])((IPartDoc)d).GetBodies2(0,false))Console.WriteLine(string.Join(",",(double[])((IBody2)b).GetBodyBox()));}}'
[DebugSW]::Run()
