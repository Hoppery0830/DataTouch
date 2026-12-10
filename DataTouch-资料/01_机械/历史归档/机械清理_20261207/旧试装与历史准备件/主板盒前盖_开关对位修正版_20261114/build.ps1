$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_开关对位修正版_20261114\CorrectFront.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::CorrectFront('D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_开关对位修正版_20261114')
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_开关对位修正版_20261114\ExportCurrentSTL.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_开关对位修正版_20261114')
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_开关对位修正版_20261114\CompactCheck.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactCheck]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_开关对位修正版_20261114')
