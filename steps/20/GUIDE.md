# 20 把已有检查放进pre-commit

本章只完成：用一个hook调度已经跑过的Ruff。

开始前：直接Ruff检查已经通过。

完成后：pre-commit输出Ruff check ... Passed。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-20.svg)

## 先理解

理解原仓库pre-commit时，先认清它是在调度hooks。

### 配置描述调哪项检查

hook仍调相同Ruff规则；language: python和固定additional_dependencies让pre-commit准备独立环境，本机和Linux均可运行。

### 在Git仓库里运行

本机用教材虚拟环境的python.exe -m pre_commit启动；hook的解释器由pre-commit管理，不依赖激活脚本。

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
git switch -c lesson/20
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：最后一行应是lesson/20；后续只在这个分支修改。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
lesson/20
```

结果不同时：分支已存在时，用git switch lesson/20回到它；有未提交改动时先保存自己的工作，不强制覆盖。

### 2. 把本章已有文件放进练习目录

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
New-Item -ItemType Directory -Force -Path '.github\workflows' | Out-Null
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\20\.github\workflows\ci.yml' -Destination '.github\workflows\ci.yml' -Force
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\20\.pre-commit-config.yaml' -Destination '.pre-commit-config.yaml' -Force
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\20\.gitattributes' -Destination '.gitattributes' -Force
```


预期：复制成功通常没有输出；仅覆盖本章列出的文件，前面其他文件继续保留。

结果不同时：Copy-Item报找不到源文件时核对教程目录。提示符前的当前目录必须是你的练习仓库。

### 3. 在练习仓库运行hook

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
& 'D:\CI\msprof-ci-course-windows\.venv\Scripts\python.exe' -m pre_commit run --all-files
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：Ruff check一行显示Passed。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
Ruff check................................................Passed
```

结果不同时：not in a Git repository时先确认已cd到练习仓库；Failed时继续读该hook下面的具体Ruff规则，不跳过hook。

### 4. 保存并推送本章改动

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git diff --stat
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git add '.github/workflows/ci.yml' '.pre-commit-config.yaml' '.gitattributes'
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "ci: lesson 20"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push -u origin lesson/20
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：diff应只包含本章文件；commit显示新提交，push后GitHub能看到lesson/20。

结果不同时：出现nothing to commit时先核对文件是否复制到练习目录。push认证失败时先用浏览器核对账号，git push时按Git Credential Manager提示登录；不要继续提交别的改动。

### 5. 按第7章的方式提出本章PR

1. 确认base是main，compare是lesson/20。
2. 填写本章标题，点击Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/20?expand=1


预期：看到一个Open状态的PR。本章只跟踪这一个PR。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

本机和CI的pre-commit都执行同一hook并通过。

本章验收后，按第8章已学的Merge pull request、Confirm merge合入；下一章再从更新后的main开始。

## 想一想

pre-commit是不是又一种求和测试？

不是。它负责调度检查，本节调的就是上一章Ruff。
