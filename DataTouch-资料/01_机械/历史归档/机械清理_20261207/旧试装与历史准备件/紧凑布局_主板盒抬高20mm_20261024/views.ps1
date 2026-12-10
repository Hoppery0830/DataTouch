$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.swconst.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\紧凑布局_主板盒抬高20mm_20261024\CleanViews.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll','F:\SW2025\SOLIDWORKS\SolidWorks.Interop.swconst.dll'
[CleanViews]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\紧凑布局_主板盒抬高20mm_20261024')

