# 34 沿构建子文件追到真实入口

本章只完成：从.build_mindstudio_job.yml追到实际产品构建。

开始前：已经知道主文件在哪里调用构建子workflow。

完成后：能说明参数、环境、工具包和构建包怎样接起来。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-34.svg)

## 先理解

不要停在一行uses或bash入口；继续找到真正执行的命令。

### 参数追到使用位置

runs_on_arch用于构建Runner；IMAGE_FLAG等值决定容器环境，名称与实际资源分别核对。

### 工具包再调用工具仓入口

子文件下载MindStudio-CI并调用build.sh msprof；当前保存实现继续进入工具仓build.py。

### 产物名称沿主从文件对上

构建输出位于code/artifacts；上传名称使用调用方传入前缀加run_number。

## 按顺序做

### 1. 只读构建子文件

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\msprof-ci-course-windows'
Get-Content -LiteralPath 'sources\.build_mindstudio_job.yml' -Encoding UTF8
```


预期：显示参数、runs-on、镜像、工具包调用与上传配置。这里只查看文本。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
<构建子workflow原文>
```

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 2. 继续追工具包调用

1. 选择构建Runner和工具包调用区块。
2. 再切到工具包入口页，找到产品构建的调度位置。

页面：#source/build


预期：能说出“主文件with → 子文件参数/环境 → 工具包 → build.py → 制品”。

## 本章验收

能从主文件的构建uses一路找到build.py与上传产物。

## 想一想

子文件声明了参数就代表它一定生效吗？

不代表，还要找到参数真正被读取的位置。
