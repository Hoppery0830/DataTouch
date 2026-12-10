$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.swconst.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\侧舱布局_80mm摄像头板占位_20261024\SideViews.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll','F:\SW2025\SOLIDWORKS\SolidWorks.Interop.swconst.dll'
[SideViews]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\侧舱布局_80mm摄像头板占位_20261024')


