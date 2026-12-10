$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114\InvertedFront.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::InvertedFront('D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114')
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114\ExportCurrentSTL.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114')
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114\CompactCheck.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactCheck]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114')
