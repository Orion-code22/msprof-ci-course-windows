# 35 找出原UT到底跑了什么

本章只完成：追到UT真正调用的测试入口与范围。

开始前：已经知道构建工具包怎样调度命令。

完成后：能确认CI_PR_UT与build.py test的关系及覆盖边界。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-35.svg)

## 先理解

任务叫UT不等于仓库里每种测试都已经执行。

### UT用开关选择另一条路

子文件设置CI_PR_UT=1，再进入同一个工具包入口；保存的实现走build.py test。

### 范围以实际脚本为准

build.py test依次运行C++与主Python UT，不自动包含misc或NPU系统测试。

### 看参数有没有被实际消费

UT声明runs_on_arch，但当前runs-on固定x86。不能只凭参数名宣称做过ARM UT。

## 按顺序做

### 1. 只读UT子文件

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\msprof-ci-course-windows'
Get-Content -LiteralPath 'sources\.ut_mindstudio_job.yml' -Encoding UTF8
```


预期：找到CI_PR_UT、runs-on与工具包调用，不启动正式UT。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
<UT子workflow原文>
```

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 2. 在地图核对UT分支

1. 选择UT环境与调用区块。
2. 切到保存的工具包分支说明，核对最终命令是build.py test。

页面：#source/ut


预期：能列出实际入口，以及该入口没有自动覆盖的测试范围。

## 本章验收

能指出UT入口与实际范围，并解释架构参数的使用差异。

## 想一想

UT Job成功能直接说明NPU系统测试成功吗？

不能，它们是不同入口、环境与验证范围。
