$ErrorActionPreference='Stop'
$b='D:\Develop\ESP32CODE\DataTouch\3D模型'
$w=Join-Path $b '主体交付准备_20261128'
$o=Join-Path $b 'DataTouch_主体设备_SW2024_20261128\01_SW2024模型'
$dll='F:\SW2025\SOLIDWORKS\SolidWorks.Interop.sldworks.dll'
Add-Type -Path $dll
Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $w 'ConvertTop.cs'))) -ReferencedAssemblies $dll
[ConvertTop]::Run($w,$o)