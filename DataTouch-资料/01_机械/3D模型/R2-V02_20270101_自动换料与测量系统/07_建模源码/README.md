# 独立重建 V16

复制整个 `07_建模源码` 文件夹到可写位置。V3、V4、V5、V6、V7 和 V11 是 V16 读取的函数片段、原机 BREP 以及参考包络，不含历代整机交付物。保留相对路径。只运行 V16 入口。计算会在当前目录生成文件，建议在副本中运行。

在 Windows PowerShell 中进入本目录。已验证 Python 3.13.9、CadQuery 2.8.0。几何生成只需 Python 和 CadQuery。

```powershell
python -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m pip install cadquery==2.8.0
$env:PYTHONUTF8 = "1"
Set-Location V16
& $py v16.py
& $py validate.py
& $py v16.py parts
& $py v16.py check | Tee-Object -FilePath check.txt
```

- 默认生成 home、load、scan、zero 四份 STEP 及 data.json，custom 保留最初的 27 份代表件校验集。validate.py 以本次 218 个对象为基线，改结构后须更新断言。
- parts 生成 individual 文件夹，含 117 份按原标识命名的单件和 groups.json。按物料目录下的零件索引对照中文交付文件。check 输出 checked 工况，出现 CLASH 时复查对应零件对。
- base.py 定义底机与送料机构，v16.py 处理零件替换、紧固件、姿态、导出及检查。运行脚本时会读取并执行本目录内的依赖片段，修改段落边界时需同步更新入口。

## 重新生成演示

直接查看交付 HTML 无需安装依赖。重新制作时在上一步的 V16 目录执行以下命令。视频需要 Node.js、Microsoft Edge 和 Python 的 imageio-ffmpeg，脚本通过 PATH 查找 python。

```powershell
$env:PATH = "$(Split-Path $py);$env:PATH"
& $py -m pip install imageio-ffmpeg
npm.cmd install --no-save three@0.160.1 playwright-core@1.66.1
node render.cjs html
node render.cjs movie
```

第一条 node 命令只生成 V16.html，第二条同时生成截图和 V16.mp4。view.txt 定义镜头和运动时间轴，修改机械行程后须同步更新。
