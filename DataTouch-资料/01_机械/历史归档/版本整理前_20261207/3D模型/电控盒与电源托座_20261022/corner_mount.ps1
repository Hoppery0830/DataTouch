$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\电控盒与电源托座_20261022\BuildElectronics.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[BuildElectronics]::CornerMountAndSixthVent('D:\Develop\ESP32CODE\DataTouch\3D模型\电控盒与电源托座_20261022')

