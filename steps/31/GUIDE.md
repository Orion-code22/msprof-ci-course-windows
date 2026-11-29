# 31 让接收器回复一条确认

本章只完成：在同一个PR收到带head与运行链接的回复。

开始前：第30章PR仍Open，接收器只查询不回复。

完成后：更新接收器后，再评论compile会收到机器人确认。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-31.svg)

## 先理解

写评论需要单独权限，回复内容要准确表达做了什么。

### reply与inspect分工

reply通过needs取得inspect的head，并单独拥有写评论的权限。

### 确认收到与构建结论分开

回复只写收到compile、head和运行链接，不把接收成功写成构建成功。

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
git switch -c lesson/31
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：最后一行应是lesson/31；后续只在这个分支修改。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
lesson/31
```

结果不同时：分支已存在时，用git switch lesson/31回到它；有未提交改动时先保存自己的工作，不强制覆盖。

### 2. 把本章已有文件放进练习目录

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
New-Item -ItemType Directory -Force -Path '.github\workflows' | Out-Null
Copy-Item -LiteralPath 'D:\CI\msprof-ci-course-windows\steps\31\.github\workflows\comment.yml' -Destination '.github\workflows\comment.yml' -Force
```


预期：复制成功通常没有输出；仅覆盖本章列出的文件，前面其他文件继续保留。

结果不同时：Copy-Item报找不到源文件时核对教程目录。提示符前的当前目录必须是你的练习仓库。

### 3. 保存并推送本章改动

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git diff --stat
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git add '.github/workflows/comment.yml'
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git commit -m "ci: lesson 31"
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git push -u origin lesson/31
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：diff应只包含本章文件；commit显示新提交，push后GitHub能看到lesson/31。

结果不同时：出现nothing to commit时先核对文件是否复制到练习目录。push认证失败时先用浏览器核对账号，git push时按Git Credential Manager提示登录；不要继续提交别的改动。

### 4. 按第7章的方式提出本章PR

1. 确认base是main，compare是lesson/31。
2. 填写本章标题，点击Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/31?expand=1


预期：看到一个Open状态的PR。本章只跟踪这一个PR。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 5. 先合入，再回到上一章PR

1. 先把本章配置PR合入main。
2. 重新打开第30章保留的PR。
3. 再评论一次compile，等Compile comment完成。

预期：收到机器人回复，包含head与运行链接。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

本章配置合入后，第30章PR里出现带head与运行URL的机器人确认。

完成回复验证后，可以把第30章的README PR按第8章合入。下一章从最新main开始。

## 想一想

reply为success，代表整条构建都通过吗？

不代表，只说明回写动作成功。
