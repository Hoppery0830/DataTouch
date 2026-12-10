$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\交付准备_20261116\Handoff.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll','System.Web.Extensions'
[Handoff]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\交付准备_20261116')
