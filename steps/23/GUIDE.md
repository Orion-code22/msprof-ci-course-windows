# 23 真正编译一个C++程序

本章只完成：把summary.cpp编译为能输出20的程序。

开始前：打开准备页说明的Developer PowerShell，确认cl.exe可用；云端仍用Linux编译器。

完成后：本机build\native_sum.exe执行输出20；云端build/native_sum输出相同结果。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-23.svg)

## 先理解

给构建任务换上一个可观察的真实产物。

### 源文件与产物分开

summary.cpp是同一份源码；Windows由MSVC生成native_sum.exe，Linux由c++生成native_sum，两个二进制不能混用。

### 三条命令有输入与输出

先创建build，再用cl.exe编译；/Fe指定exe、/Fo指定obj、/MT使用静态运行库。编译失败就停止，不执行旧程序。

## 按顺序做

### 1. 从最新main建立本章分支

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git switch main
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git pull --ff-only
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git switch -c lesson/23
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：最后一行应是lesson/23；后续只在这个分支修改。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
lesson/23
```

结果不同时：分支已存在时，用git switch lesson/23回到它；有未提交改动时先保存自己的工作，不强制覆盖。

### 2. 把本章已有文件放进练习目录

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
New-Item -ItemType Directory -Force -Path '.github\workflows' | Out-Null
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\23\.github\workflows\ci.yml' -Destination '.github\workflows\ci.yml' -Force
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\23\summary.cpp' -Destination 'summary.cpp' -Force
```


预期：复制成功通常没有输出；仅覆盖本章列出的文件，前面其他文件继续保留。

结果不同时：Copy-Item报找不到源文件时核对教程目录。提示符前的当前目录必须是你的练习仓库。

### 3. 在本机编译并执行

本机 Developer PowerShell（已准备 cl.exe）

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
New-Item -ItemType Directory -Force -Path 'build' | Out-Null
Remove-Item -LiteralPath '.\build\native_sum.exe' -ErrorAction SilentlyContinue
cl.exe /nologo /EHsc /MT /Febuild\native_sum.exe /Fobuild\summary.obj summary.cpp
if ($LASTEXITCODE -ne 0) { throw '编译失败，先修复错误。' }
& '.\build\native_sum.exe'
if ($LASTEXITCODE -ne 0) { throw '原生程序执行失败。' }
```


预期：mkdir和编译成功通常无输出，最后执行程序时显示20。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
20
```

结果不同时：找不到cl.exe时，先按准备页初始化当前Developer PowerShell；错误指向summary.cpp时先修第一处语法错误。系统、CPU和运行库不匹配时不要运行其他平台的程序。

### 4. 保存并推送本章改动

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git diff --stat
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git add '.github/workflows/ci.yml' 'summary.cpp'
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "ci: lesson 23"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push -u origin lesson/23
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：diff应只包含本章文件；commit显示新提交，push后GitHub能看到lesson/23。

结果不同时：出现nothing to commit时先核对文件是否复制到练习目录。push认证失败时先用浏览器核对账号，git push时按Git Credential Manager提示登录；不要继续提交别的改动。

### 5. 按第7章的方式提出本章PR

1. 确认base是main，compare是lesson/23。
2. 填写本章标题，点击Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/23?expand=1


预期：看到一个Open状态的PR。本章只跟踪这一个PR。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

本机和CI都生成并运行native_sum，输出20。

本章验收后，按第8章已学的Merge pull request、Confirm merge合入；下一章再从更新后的main开始。

## 想一想

只看到文件存在就能证明本次构建成功吗？

不够，可能是旧文件；还要看本次编译状态并运行新产物。
