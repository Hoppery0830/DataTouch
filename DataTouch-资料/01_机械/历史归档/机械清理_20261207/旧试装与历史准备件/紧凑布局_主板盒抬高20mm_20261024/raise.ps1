$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\紧凑布局_主板盒抬高20mm_20261024\CompactBuild.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::RaiseBox('D:\Develop\ESP32CODE\DataTouch\3D模型\紧凑布局_主板盒抬高20mm_20261024')
