# 26 让下游只使用上游的包

本章只完成：在新的Job里验证保存下来的构建包。

开始前：GitHub已经能保存制品。

完成后：smoke在独立目录验证归档，日志显示SMOKE PASS。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-26.svg)

## 先理解

needs负责等待，download-artifact负责文件交接，两种职责终于接起来。

### 按同名取得本次制品

smoke依赖build，并使用同一架构、run_id、run_attempt组成的名称。

### 离开源码目录再执行

本机Windows包只在本机Windows冒烟，云端Linux包在匹配的Linux Runner冒烟；不跳过system/arch/source_sha校验。

### 平台不只看CPU名字

系统、CPU与C++运行库都要匹配。遇到GLIBCXX版本缺失，应使用对应构建目标的运行环境。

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
git switch -c lesson/26
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：最后一行应是lesson/26；后续只在这个分支修改。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
lesson/26
```

结果不同时：分支已存在时，用git switch lesson/26回到它；有未提交改动时先保存自己的工作，不强制覆盖。

### 2. 把本章已有文件放进练习目录

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
New-Item -ItemType Directory -Force -Path '.github\workflows' | Out-Null
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\26\.github\workflows\ci.yml' -Destination '.github\workflows\ci.yml' -Force
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\26\smoke_artifact.py' -Destination 'smoke_artifact.py' -Force
```


预期：复制成功通常没有输出；仅覆盖本章列出的文件，前面其他文件继续保留。

结果不同时：Copy-Item报找不到源文件时核对教程目录。提示符前的当前目录必须是你的练习仓库。

### 3. 先验证本地同一归档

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
& 'D:\CI\msprof-ci-course-windows\.venv\Scripts\python.exe' smoke_artifact.py
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：末尾显示SMOKE PASS及真实manifest。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
...
SMOKE PASS: <本机system、arch、source_sha>
```

结果不同时：找不到归档时先看前一组打包结果；系统／CPU／源码版本不匹配时核对清单，不删除断言。GLIBCXX缺失时核对构建与运行环境。

### 4. 保存并推送本章改动

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git diff --stat
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git add '.github/workflows/ci.yml' 'smoke_artifact.py'
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "ci: lesson 26"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push -u origin lesson/26
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：diff应只包含本章文件；commit显示新提交，push后GitHub能看到lesson/26。

结果不同时：出现nothing to commit时先核对文件是否复制到练习目录。push认证失败时先用浏览器核对账号，git push时按Git Credential Manager提示登录；不要继续提交别的改动。

### 5. 按第7章的方式提出本章PR

1. 确认base是main，compare是lesson/26。
2. 填写本章标题，点击Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/26?expand=1


预期：看到一个Open状态的PR。本章只跟踪这一个PR。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

远端smoke实际成功并打印SMOKE PASS。

本章验收后，按第8章已学的Merge pull request、Confirm merge合入；下一章再从更新后的main开始。

## 想一想

为什么只在源码目录import一次不够？

它可能用到旁边的源码，掩盖包里漏文件；独立目录能验证交付包。
