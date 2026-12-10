$ErrorActionPreference='Stop'
Add-Type -Path 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path 'D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒_M3打印螺纹_减薄48mm_20261112\CompactCheck.cs' -ReferencedAssemblies 'F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
[CompactCheck]::Run('D:\Develop\ESP32CODE\DataTouch\3D模型\主板盒_M3打印螺纹_减薄48mm_20261112')






