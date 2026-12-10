$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\侧下电控舱一体布局_20261024\CompactBuild.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactBuild]::SideLayout('D:\Develop\ESP32CODE\DataTouch\3D模型\侧下电控舱一体布局_20261024')
