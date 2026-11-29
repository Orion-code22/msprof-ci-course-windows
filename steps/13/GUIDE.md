# 13 理解失败并修复同一PR

本章只完成：观察退出码1怎样让CI失败，再恢复成功。

开始前：仓库代码已经能运行。

完成后：同一个PR保留先失败、后成功两次记录。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-13.svg)

## 先理解

CI用进程状态判断步骤成败，不能只看打印了什么。

### 0与非零是状态通道

正常命令通常返回0；exit 1明确报告失败。打印20不抵消后一个步骤的失败。

### 修复继续推原分支

新的提交会更新同一个PR并产生新运行，不需要再建一个修复PR。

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
git switch -c lesson/13
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：最后一行应是lesson/13；后续只在这个分支修改。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
lesson/13
```

结果不同时：分支已存在时，用git switch lesson/13回到它；有未提交改动时先保存自己的工作，不强制覆盖。

### 2. 复制故意失败的workflow

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\13\failure-ci.yml' -Destination '.github\workflows\ci.yml' -Force
```


预期：复制成功无输出；这份文件的最后一步明确是exit 1。

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 3. 保存并推送本章改动

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git diff --stat
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git add '.github/workflows/ci.yml'
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "ci: lesson 13"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push -u origin lesson/13
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：diff应只包含本章文件；commit显示新提交，push后GitHub能看到lesson/13。

结果不同时：出现nothing to commit时先核对文件是否复制到练习目录。push认证失败时先用浏览器核对账号，git push时按Git Credential Manager提示登录；不要继续提交别的改动。

### 4. 按第7章的方式提出本章PR

1. 确认base是main，compare是lesson/13。
2. 填写本章标题，点击Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/13?expand=1


预期：看到一个Open状态的PR。本章只跟踪这一个PR。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 5. 先观察预期的失败

1. 打开本章PR的Mini CI运行。
2. 进入check，找到最后的exit 1步骤。

预期：前面的程序打印20；最后Step失败，日志包含exit code 1。这就是本章故意制造的结果。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 6. 在同一分支修复并推送

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\13\.github\workflows\ci.yml' -Destination '.github\workflows\ci.yml' -Force
git add .github/workflows/ci.yml
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "fix: restore successful step"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：新提交替换exit 1为正常echo；同一个PR会出现第二次运行。

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 7. 核对修复后的新运行

1. 仍在同一个PR里，打开最新提交对应的运行。

预期：最新运行Success，最后一步显示previous step succeeded。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

最新提交的运行成功，旧失败记录仍能打开。

本章验收后，按第8章已学的Merge pull request、Confirm merge合入；下一章再从更新后的main开始。

## 想一想

删掉报错文字但仍exit 1会怎样？

仍失败；关键是退出码。
