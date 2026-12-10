$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\交付准备_20261116\ValidatePackage.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll','System.Web.Extensions'
[ValidatePackage]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\DataTouch_整机交付_SW2024_20261116\01_SW2024原生模型','D:\Develop\ESP32CODE\DataTouch\3D模型\交付准备_20261116')
