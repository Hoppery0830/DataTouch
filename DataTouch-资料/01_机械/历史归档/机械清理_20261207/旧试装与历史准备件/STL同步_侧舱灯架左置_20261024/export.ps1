$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\STL同步_侧舱灯架左置_20261024\ExportCurrentSTL.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\STL同步_侧舱灯架左置_20261024')
