# Windows 配置执行步骤（直接交给Codex）

请Codex读取本文件，逐步执行并核对结果。任务只包括配置环境、接上现有练习库、验证前23章。**第24章还没学，不提前打包，不提交或推送PR。**

全部命令在Windows PowerShell 5.1或PowerShell 7中执行，不在cmd、Git Bash或WSL终端中执行。每步失败先解决，不继续粘贴后面的命令。管理员确认、网页登录、安装器要求的重启由用户完成；不能绕过公司限制。

## 1．确认教材位置和机器

先读README及WINDOWS_SETUP_FOR_CODEX.md。教材通过Code → Download ZIP下载，解压后应为以下目录；缺少文件时先调整解压位置，不创建空教材冒充。

```powershell
$ErrorActionPreference = 'Stop'
$courseBook = 'D:\CI\msprof-ci-course-windows'
$courseLab = 'D:\CI\myprof-ci-02'
$coursePython = Join-Path $courseBook '.venv\Scripts\python.exe'
$PSVersionTable
[Environment]::Is64BitOperatingSystem
[Environment]::Is64BitProcess
$env:PROCESSOR_ARCHITECTURE
Get-PSDrive -Name D
if (-not (Test-Path (Join-Path $courseBook 'index.html'))) { throw '请先完整解压教材到指定D盘目录。' }
if (-not (Test-Path (Join-Path $courseBook 'steps\24\package_artifact.py'))) { throw '教材不完整。' }
Set-Location $courseBook
```

预期：Windows x64、64位PowerShell、D盘存在，教材包含index.html、assets、data、steps。ARM Windows、32位进程或没有D盘时先说明实际差异，不能套用x64验收结果。

## 2．检测工具，只补装缺项

```powershell
Get-Command git, py, winget -ErrorAction SilentlyContinue | Select-Object Name, Source
if (Get-Command git -ErrorAction SilentlyContinue) { git --version }
if (Get-Command py -ErrorAction SilentlyContinue) { py -3.13 --version }
$courseVswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
if (Test-Path $courseVswhere) {
    & $courseVswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
}
```

预期：记录Git、Python 3.13和x64 MSVC是否存在。普通窗口找不到cl.exe不一定没安装，需执行第5步初始化。

## 3．安装缺少的软件

**仅执行缺项对应的命令。** 先用winget show核对包身份与当前版本；包不可用时使用WINDOWS_SETUP_FOR_CODEX.md中的官方安装入口，不能随意换成来历不明的安装包。

Git缺失时：

```powershell
winget show --id Git.Git --exact --source winget
if ($LASTEXITCODE -ne 0) { throw '请改用Git for Windows官方安装入口。' }
winget install --id Git.Git --exact --source winget --accept-source-agreements --accept-package-agreements
if ($LASTEXITCODE -ne 0) { throw 'Git安装尚未成功，检查安装器、权限和网络。' }
```

Python 3.13缺失时（保留已有其他版本）：

```powershell
winget show --id Python.Python.3.13 --exact --source winget
if ($LASTEXITCODE -ne 0) { throw '请改用Python官方64位安装器。' }
winget install --id Python.Python.3.13 --exact --source winget --scope user --accept-source-agreements --accept-package-agreements
if ($LASTEXITCODE -ne 0) { throw 'Python安装尚未成功。' }
```

C++工具缺失时：

```powershell
winget show --id Microsoft.VisualStudio.2022.BuildTools --exact --source winget
if ($LASTEXITCODE -ne 0) { throw '请改用微软C++ Build Tools官方安装器。' }
winget install --id Microsoft.VisualStudio.2022.BuildTools --exact --source winget --accept-source-agreements --accept-package-agreements --override '--wait --passive --norestart --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended'
if ($LASTEXITCODE -ne 0) { throw '检查安装器结果；如需重启，先让用户重启后从检测步骤恢复。' }
```

MSVC需要C++ x64/x86工具、Windows SDK和相关库。已装Visual Studio但缺组件时，用Visual Studio Installer修改已有实例补齐，不重复安装多个实例。不能因为winget显示“已安装”就跳过最终编译验证。

包标识可在[微软winget公开清单](https://github.com/microsoft/winget-pkgs)核对。安装器可使用默认系统目录；教材、练习和虚拟环境位于D盘。

安装完成后打开新的PowerShell，重新执行第1步变量定义；或只刷新当前进程PATH：

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
git --version
if ($LASTEXITCODE -ne 0) { throw 'Git仍不可用。' }
py -3.13 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.13仍不可用，请检查启动器和安装路径。' }
```

## 4．创建D盘虚拟环境

```powershell
Set-Location $courseBook
if (-not (Test-Path $coursePython)) {
    py -3.13 -m venv (Join-Path $courseBook '.venv')
    if ($LASTEXITCODE -ne 0) { throw '创建虚拟环境失败。' }
}
& $coursePython -c "import sys; print(sys.executable); print(sys.version); assert sys.version_info[:2] == (3, 13)"
if ($LASTEXITCODE -ne 0) { throw '已有虚拟环境不是3.13；先核对来源，不直接删除用户环境。' }
& $coursePython -m pip install -r (Join-Path $courseBook 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw '依赖安装失败。' }
& $coursePython -m ruff --version
& $coursePython -m pre_commit --version
```

预期：解释器路径在教材的.venv\Scripts中，版本3.13；Ruff为0.9.10、pre-commit为4.1.0。无需执行Activate.ps1、安装Node或复制Mac环境。

## 5．让当前窗口可用MSVC

```powershell
$courseVswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
if (-not (Test-Path $courseVswhere)) { throw '未找到Visual Studio Installer。' }
$courseVs = & $courseVswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (-not $courseVs) { throw '未找到x64 MSVC工具。' }
Import-Module (Join-Path $courseVs 'Common7\Tools\Microsoft.VisualStudio.DevShell.dll')
Enter-VsDevShell -VsInstallPath $courseVs -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
Get-Command cl.exe
```

预期：显示cl.exe的实际路径。新开的普通PowerShell窗口需要重新初始化；也可以从开始菜单打开Developer PowerShell for VS。

## 6．接上已有练习库，只读检查

```powershell
New-Item -ItemType Directory -Force -Path 'D:\CI' | Out-Null
if (-not (Test-Path $courseLab)) {
    git clone https://github.com/Orion-code22/myprof-ci-02.git $courseLab
    if ($LASTEXITCODE -ne 0) { throw '克隆失败。' }
}
& $coursePython (Join-Path $courseBook 'tools\resume.py') --repo $courseLab
if ($LASTEXITCODE -ne 0) { throw '仓库检查停止，先保留并处理原有工作。' }
```

预期：身份是Orion-code22/myprof-ci-02，输出实际分支、SHA和已有后续文件。目录存在时不删除、不重克隆；若有未提交工作、未知仓库或进度变化，先报告。不要复制完整快照覆盖它。

## 7．验收UT和编译，停在第23章结束

```powershell
Set-Location $courseLab
& $coursePython -m unittest -v
if ($LASTEXITCODE -ne 0) { throw 'UT未通过。' }
New-Item -ItemType Directory -Force -Path 'build' | Out-Null
Remove-Item -LiteralPath '.\build\native_sum.exe' -ErrorAction SilentlyContinue
cl.exe /nologo /EHsc /MT /Febuild\native_sum.exe /Fobuild\summary.obj summary.cpp
if ($LASTEXITCODE -ne 0) { throw '编译失败，不运行旧exe。' }
& '.\build\native_sum.exe'
if ($LASTEXITCODE -ne 0) { throw '程序执行失败。' }
```

预期：**Ran 4 tests、OK、最后输出20**。这是本次配置任务的终点，不执行package_artifact.py、ci_entry.py build或smoke，不提前完成第24章。

## 8．交接给用户继续学习

Codex应汇报：工具版本、Python实际路径、仓库身份与SHA、4个UT结果、编译命令和20、尚未完成的安装或权限事项。

然后打开 `D:\CI\msprof-ci-course-windows\index.html`，让用户点击“从第24章开始”。必要的兼容调整由课件接续页建立独立分支、显示diff并按已有PR流程处理；这次安装任务不替用户提交、推送或合并。

本机Docker不是上述步骤的前置条件。只有用户复习第21、22章时再按官方说明安装Docker Desktop与所需后端，不能为从第24章继续学习而额外改动虚拟化设置。
