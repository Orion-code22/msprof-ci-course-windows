# 24 把已有产物打成一个包

本章只完成：生成包含来源记录的package.tar.gz。

开始前：已完成Windows准备页的第23章验收：4个UT成功，MSVC程序输出20；现在才开始学习打包。

完成后：dist/package.tar.gz包含两个程序与manifest.json。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-24.svg)

## 先理解

下游要取得哪些文件，本章先把交付边界确定下来。

### 包里只放需要的三个文件

同样只打包profiler.py、当前系统的原生程序和manifest.json；Windows为native_sum.exe，Linux为native_sum。

### manifest记录来源

记录system、arch与source_sha，后面核对包是不是来自本次构建。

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
git switch -c lesson/24
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：最后一行应是lesson/24；后续只在这个分支修改。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
lesson/24
```

结果不同时：分支已存在时，用git switch lesson/24回到它；有未提交改动时先保存自己的工作，不强制覆盖。

### 2. 把本章已有文件放进练习目录

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
New-Item -ItemType Directory -Force -Path '.github\workflows' | Out-Null
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\24\.github\workflows\ci.yml' -Destination '.github\workflows\ci.yml' -Force
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\24\package_artifact.py' -Destination 'package_artifact.py' -Force
```


预期：复制成功通常没有输出；仅覆盖本章列出的文件，前面其他文件继续保留。

结果不同时：Copy-Item报找不到源文件时核对教程目录。提示符前的当前目录必须是你的练习仓库。

### 3. 生成本章归档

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
& 'D:\CI\msprof-ci-course-windows\.venv\Scripts\python.exe' package_artifact.py
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
& 'D:\CI\msprof-ci-course-windows\.venv\Scripts\python.exe' -m tarfile -l 'dist\package.tar.gz'
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：先输出20，再创建dist\package.tar.gz；列表里恰好有profiler.py、native_sum.exe、manifest.json。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
20
已创建 dist/package.tar.gz
<本机Windows、实际CPU及source_sha清单>
<tarfile列表包含profiler.py、native_sum.exe、manifest.json>
```

结果不同时：找不到build\native_sum.exe时先确认本机MSVC编译成功；命令应在练习仓库根目录执行。云端Linux对应build/native_sum。

### 4. 保存并推送本章改动

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git diff --stat
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git add '.github/workflows/ci.yml' 'package_artifact.py'
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "ci: lesson 24"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push -u origin lesson/24
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：diff应只包含本章文件；commit显示新提交，push后GitHub能看到lesson/24。

结果不同时：出现nothing to commit时先核对文件是否复制到练习目录。push认证失败时先用浏览器核对账号，git push时按Git Credential Manager提示登录；不要继续提交别的改动。

### 5. 按第7章的方式提出本章PR

1. 确认base是main，compare是lesson/24。
2. 填写本章标题，点击Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/24?expand=1


预期：看到一个Open状态的PR。本章只跟踪这一个PR。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

归档存在且三个文件齐全。

本章验收后，按第8章已学的Merge pull request、Confirm merge合入；下一章再从更新后的main开始。

## 想一想

本地归档存在，是否等于GitHub已经保存了它？

还没有，下一章显式上传。
