$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_左下开口_竖槽_20261114\FrontBuild.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::FrontRevision('D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_左下开口_竖槽_20261114')
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_左下开口_竖槽_20261114\ExportCurrentSTL.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[ExportCurrentSTL]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒前盖_左下开口_竖槽_20261114')
