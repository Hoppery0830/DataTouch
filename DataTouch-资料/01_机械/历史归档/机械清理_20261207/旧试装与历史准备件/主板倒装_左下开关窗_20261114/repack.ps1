Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114\RepackOnly.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[RepackOnly]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\主板倒装_左下开关窗_20261114')