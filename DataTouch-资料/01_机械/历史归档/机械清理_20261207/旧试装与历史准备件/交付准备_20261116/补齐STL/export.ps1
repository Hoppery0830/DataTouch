$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\交付准备_20261116\补齐STL\ExportCurrentSTL.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\交付准备_20261116\补齐STL')
