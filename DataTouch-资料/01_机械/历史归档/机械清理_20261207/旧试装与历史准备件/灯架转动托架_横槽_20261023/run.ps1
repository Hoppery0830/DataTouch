$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\灯架转动托架_横槽_20261023\LampSlot.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[LampSlot]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\灯架转动托架_横槽_20261023')
