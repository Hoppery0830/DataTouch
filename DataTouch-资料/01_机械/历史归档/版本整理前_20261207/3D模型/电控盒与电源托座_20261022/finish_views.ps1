$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Cursor]::Position=New-Object System.Drawing.Point(5,5)
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\电控盒与电源托座_20261022\FinishViews.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[FinishViews]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\电控盒与电源托座_20261022')
