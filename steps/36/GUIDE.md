# 36 追踪原包怎样进入NPU冒烟

本章只完成：从ARM制品名追到.run安装与ST入口。

开始前：已经读过主文件、构建与UT子文件。

完成后：能解释构建包到PreSmoke的交接及真实硬件要求。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-36.svg)

## 先理解

这是把前面的制品知识放回msprof原流水线的最后一步。

### 先对上传与取得的名称

主文件给ARM构建与冒烟传相同前缀，两边追加run_number，形成对应的制品名。

### 包先安装，再执行ST

冒烟选择.run并执行--install，加载CANN环境后进入test/st调用run_all.sh。

### 核对版本与硬件输入

冒烟重新取得PR并合并目标分支，须核对与构建是否同一版本；实际ST还需要驱动、CANN及两张NPU。普通教学容器不提供这些硬件。

## 按顺序做

### 1. 只读冒烟子文件

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\msprof-ci-course-windows'
Get-Content -LiteralPath 'sources\.presmoke.yml' -Encoding UTF8
```


预期：找到制品名称、.run安装、CANN环境与ST命令。读取文件不会执行这些命令。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
<冒烟子workflow原文>
```

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 2. 在地图连起制品与安装

1. 找到按名称取得制品的区块。
2. 沿着.run安装与set_env.sh继续看到run_all.sh。
3. 用构建包来源与测试环境解释整条交接。

页面：#source/smoke


预期：能说明“ARM构建 → 同名制品 → 安装 → NPU ST → post回写”，并指出需要真实平台核对的部分。

## 本章验收

能从构建产物一路解释到NPU ST，并分别说清源码版本、软件环境与硬件条件。

## 想一想

只知道两边是同一个PR编号，足以证明测试了同一版本吗？

不足以，还要核对具体head、base与实际测试提交。
