# 09 同步本机main

本章只完成：把已经合并的远端main拉回本机。

开始前：网页main已更新，本机还在练习分支。

完成后：本机切回main并包含新增文字。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-09.svg)

## 先理解

远端合并不替你更新本地副本；下一次练习要从新main出发。

### switch负责切换位置

git switch main让工作区回到本地main。

### pull负责同步远端

git pull --ff-only拉取并快进到远端main。最后再用status与README核对。

## 按顺序做

### 1. 切回并同步main

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git switch main
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git pull --ff-only
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
Get-Content -LiteralPath README.md -Encoding UTF8 | Select-Object -Last 3
git status --short
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：显示更新摘要或Already up to date.；当前分支为main，README包含新增文字；最后status为空。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
<更新摘要>
main
...
我的第一次CI练习。
<最后status无输出>
```

结果不同时：提示本地改动会被覆盖时先用git status检查并保存自己的工作；--ff-only失败时先停下来核对历史，不使用强制命令。

## 本章验收

当前是main，README已同步，工作区干净。

## 想一想

下一次新分支应该从哪里建立？

从刚更新后的main建立，带上已经合入的修改。
