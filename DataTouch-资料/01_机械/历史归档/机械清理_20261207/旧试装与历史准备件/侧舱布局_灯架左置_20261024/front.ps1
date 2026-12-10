$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.swconst.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\侧舱布局_灯架左置_20261024\FrontView.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll','F:\SW2025\SOLIDWORKS\SolidWorks.Interop.swconst.dll'
[FrontView]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\侧舱布局_灯架左置_20261024')


