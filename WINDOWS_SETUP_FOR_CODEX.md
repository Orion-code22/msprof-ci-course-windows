# 给公司Windows电脑上的Codex：安装与接续说明

用户还没有学习第24章。目标是准备Windows环境、确认前23章已有代码可运行，然后让用户亲手从第24章开始。不要提前运行打包或替用户做完第24章。

具体的按序命令见 [WINDOWS_EXECUTION_STEPS.md](WINDOWS_EXECUTION_STEPS.md)。先读本文件确认范围，再按执行步骤检测、安装和验收。

## 给Codex的任务（整段交给它）

请先读取本文件与教材README，检测公司电脑，再安装缺少的工具并实际验收。

- 教材固定为 `D:\CI\msprof-ci-course-windows`。如果下载目录名带-main，先保留全部文件并调整目录名，确保index.html与assets、data、steps在同一层。
- 练习固定为 `D:\CI\myprof-ci-02`，远端必须是 `Orion-code22/myprof-ci-02`。这是已有学习仓库，保留Git历史。存在本地目录时先检查，不能删除后重建、重置分支或覆盖未提交改动。
- 目标是Windows 10/11、x64原生PowerShell。先记录系统与CPU、PowerShell版本、D盘是否存在、Git、Python及C++工具是否已可用。若实际是ARM Windows或D盘不可用，明确报告差异，不假装验收成功。
- 只补装缺项：Git for Windows；Python 3.13 64位的维护版本（保留其他Python）；Microsoft C++ Build Tools，包含x64/x86 MSVC工具和Windows SDK。无需完整Visual Studio IDE。
- 优先检查winget及其包信息后使用官方包；若winget不可用，使用下表官方安装入口。安装器允许的系统工具路径可保留默认，项目与虚拟环境必须放D盘。安装后刷新当前进程环境或打开新终端，不据旧PATH误报安装失败。
- 安装涉及管理员确认、重启或网页登录时说明具体需要用户做什么。不要读取或迁移其他电脑的Token、Cookie、Git凭据，也不要修改机器级安全策略或覆盖既有全局Git配置。
- 用 `py -3.13 -m venv D:\CI\msprof-ci-course-windows\.venv` 创建教材环境；已有可用的3.13环境则复用。用其Scripts\python.exe安装教材requirements.txt。不要复制Mac的.venv，不要求执行Activate.ps1。
- 按下面说明在当前PowerShell中初始化MSVC。不要仅凭安装器结束就宣称cl.exe已经可用。
- 克隆或检查练习库，先用教材tools\resume.py只读检查。遇到未知文件改动或未提交工作，保留现场并说明；兼容迁移按HTML的“换电脑后继续”执行。
- 实际验收：教材虚拟环境的Python能运行4个UT；MSVC编译现有summary.cpp得到build\native_sum.exe，执行输出20。不要在这次环境安装任务里调用package_artifact.py、ci_entry.py build或smoke；打包是用户接下来要学的第24章。
- 只做环境安装和上述本地验收，不替用户提交、推送、创建PR、评论或合并。完成时给出版本、实际命令、结果和剩余阻塞，并让用户打开index.html的接续页。

## 需要哪些工具

| 工具 | 用途 | 官方入口 |
| --- | --- | --- |
| Git for Windows（含Git Credential Manager） | 克隆已有库、分支、提交和推送 | https://gitforwindows.org/ |
| Python 3.13 64位 | 本机业务、UT与打包；虚拟环境单独放D盘 | https://www.python.org/downloads/windows/ |
| C++ Build Tools + Windows SDK | 本机把summary.cpp编译为.exe | https://learn.microsoft.com/en-us/cpp/build/building-on-the-command-line |
| Windows PowerShell 5.1或PowerShell 7 | 执行课件本机命令，5.1兼容不强制另装7 | Windows自带5.1；https://learn.microsoft.com/en-us/powershell/scripting/install/installing-powershell-on-windows |
| 浏览器 | 离线打开HTML、在GitHub操作PR与日志 | 使用现有Edge/Chrome |

GitHub CLI不是本机必需项；创建PR、评论和合并均给出网页操作。云端评论接收器使用GitHub Runner提供的gh。

Ruff、pre-commit和PyYAML安装到教材虚拟环境；pre-commit的hook另有自己的Python环境，首次运行需要下载固定版本Ruff。

## 初始化当前窗口的MSVC

可以在开始菜单打开 **Developer PowerShell for VS**。在普通PowerShell中也可以执行：

```powershell
$ErrorActionPreference = 'Stop'
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
if (-not (Test-Path $vswhere)) { throw '先安装C++ Build Tools。' }
$vs = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (-not $vs) { throw '请补装x64 C++工具与Windows SDK。' }
Import-Module (Join-Path $vs 'Common7\Tools\Microsoft.VisualStudio.DevShell.dll')
Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
Get-Command cl.exe
```

新开的普通PowerShell窗口需要重新初始化。编译命令在课件中标为“Developer PowerShell”。

## 环境验收命令

仅在仓库身份和当前进度已核对后运行：

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
& 'D:\CI\msprof-ci-course-windows\.venv\Scripts\python.exe' -m unittest -v
if ($LASTEXITCODE -ne 0) { throw 'UT失败，先修复。' }
New-Item -ItemType Directory -Force -Path 'build' | Out-Null
Remove-Item -LiteralPath '.\build\native_sum.exe' -ErrorAction SilentlyContinue
cl.exe /nologo /EHsc /MT /Febuild\native_sum.exe /Fobuild\summary.obj summary.cpp
if ($LASTEXITCODE -ne 0) { throw '编译失败，不运行旧exe。' }
& '.\build\native_sum.exe'
if ($LASTEXITCODE -ne 0) { throw '执行失败。' }
```

预期：4个UT的OK、编译日志、最后的20。此时尚未生成第24章归档。

## Docker留到需要时

从第24章继续不依赖本机Docker。复习第21、22章时，按[Docker官方Windows安装说明](https://docs.docker.com/desktop/setup/install/windows-install/)准备Docker Desktop并选择Linux容器；检测WSL2、虚拟化及公司允许的使用方式，可能需要管理员操作或重启。安装后必须看到docker info的Server信息，并实际运行容器UT。无需切到WSL终端学习主线。

## 接续时保护进度

制作时观察到远端main结束于第23章，本机Mac还有第24章未提交文件。这不是明天的固定前提：以明天远端和本地检查为准。接续工具只迁移已知模板的兼容点；不复制整个第23章快照，不删除后续程序，不生成打包产物。未知改动必须检视后逐块移植。

完成接续兼容PR后，用户进入第24章，按自己的步骤编译并打包。Mac上的未提交内容在原电脑保留，不通过重置或强推“同步”它。
