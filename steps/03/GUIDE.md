# 03 把仓库克隆到本机

本章只完成：在终端进入刚创建的本地仓库。

开始前：第2章的GitHub仓库已经存在。

完成后：本地myprof-ci-02目录有README.md和Git历史。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-03.svg)

## 先理解

clone取得完整工作副本，后面修改都在这个目录中做。

### 云端与本地是两个位置

GitHub保存远端仓库，本机目录供你编辑。浏览器打开仓库不会自动生成本机目录。

### clone同时记住远端地址

Git通常把克隆来源命名为origin，后面用它推送和拉取。

## 按顺序做

### 1. 确认HTTPS地址

1. 在仓库主页点击绿色Code按钮。
2. 切到Local → HTTPS，地址应是https://github.com/Orion-code22/myprof-ci-02.git。

页面：https://github.com/Orion-code22/myprof-ci-02


预期：确认自己将克隆的账号和仓库名称。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 2. 在终端克隆并进入

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path 'D:\CI' | Out-Null
Set-Location 'D:\CI'
git clone https://github.com/Orion-code22/myprof-ci-02.git
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
Set-Location 'myprof-ci-02'
Get-Location
Get-ChildItem -Force
git status --short --branch
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：clone显示进度；Get-Location指向本地练习目录；Get-ChildItem列出README.md；status显示main。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
Cloning into 'myprof-ci-02'...
<克隆进度>
D:\CI\myprof-ci-02
README.md
## main...origin/main
```

结果不同时：目录已存在时先核对其中是否就是本仓库；是的话直接cd进入，不删除目录重新克隆。网络失败则先确认网页能打开本仓库。

## 本章验收

Get-Location显示练习目录，git status显示main。

## 想一想

origin指哪一份仓库？

指clone时取得代码的GitHub远端，不是本机目录名。
