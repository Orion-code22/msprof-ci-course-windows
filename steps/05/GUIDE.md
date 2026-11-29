# 05 保存一次本地提交

本章只完成：把README的一行修改保存为一个commit。

开始前：当前分支是lesson/first-change。

完成后：git log能看到新提交，工作区恢复干净。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-05.svg)

## 先理解

编辑文件只是修改工作区；commit才把这组修改记进历史。

### 先查看自己改了什么

git diff显示尚未暂存的修改；新增行前面有+。

### add与commit分工

git add选定本次要记录的文件；git commit把已选修改保存成一个版本。这一章还没有上传。

### PowerShell与程序退出码

throw会停止当前命令块；外部程序的非零退出码需要用$LASTEXITCODE核对，不能只设置ErrorActionPreference。

## 按顺序做

### 1. 给README加一行并查看

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
Add-Content -LiteralPath README.md -Value "`n我的第一次CI练习。`n" -Encoding UTF8
git diff -- README.md
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：Add-Content写入通常无输出；git diff显示新增的中文行。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
+我的第一次CI练习。
```

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 2. 设置本仓库作者并保存提交

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git config user.name "Orion-code22"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git config user.email "217613309+Orion-code22@users.noreply.github.com"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git add README.md
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "docs: add my first note"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git log -1 --oneline
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git status --short
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：config和add成功通常无输出；commit、log显示提交摘要；最后status没有输出。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
[lesson/first-change <提交ID>] docs: add my first note
<提交ID> docs: add my first note
<最后status无输出>
```

结果不同时：nothing to commit说明没有新改动可保存，先看git diff与最新git log；不要用空提交代替本章目标。

## 本章验收

log显示docs: add my first note，status为空。

## 想一想

commit完成后，GitHub已经更新了吗？

没有。这个提交现在只在本机，下一章再push。
