# 30 在真实PR评论compile

本章只完成：用一条评论取得正确PR编号和head。

开始前：main已有评论接收器。

完成后：Compile comment的inspect日志对应这次PR。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-30.svg)

## 先理解

现在只验证事件如何找到PR，不同时增加构建调度。

### 接收器从评论事件找PR编号

issue.number给出编号，再通过API查询开放状态与源head。

### 默认SHA与PR head分别理解

评论事件的默认版本来自main；接收器查询出的head才表示评论所指的PR源分支。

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
git switch -c lesson/30
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：最后一行应是lesson/30；后续只在这个分支修改。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
lesson/30
```

结果不同时：分支已存在时，用git switch lesson/30回到它；有未提交改动时先保存自己的工作，不强制覆盖。

### 2. 准备一个只改README的PR

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
Add-Content -LiteralPath README.md -Value "`n评论触发练习。`n" -Encoding UTF8
git add README.md
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "docs: try compile comment"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push -u origin lesson/30
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：只推送README改动，按第7章创建PR。

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 3. 按第7章的方式提出本章PR

1. 确认base是main，compare是lesson/30。
2. 填写本章标题，点击Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/30?expand=1


预期：看到一个Open状态的PR。本章只跟踪这一个PR。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 4. 发表评论并看接收器

1. 在这个PR的Conversation底部评论框输入compile。
2. 点击Comment。
3. 到仓库Actions打开Compile comment，点击inspect，查看PR #... head=...。

预期：日志编号与当前PR一致，head与该PR源提交对应。这个PR先保持Open，下一章还会用到。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

inspect成功显示本PR编号与head，并保留此PR待下一章使用。

## 想一想

inspect成功能证明ARM构建成功吗？

不能。它只查询PR身份，构建结果仍看Mini CI。
