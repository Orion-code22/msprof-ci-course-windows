# 33 读出msprof主文件的骨架

本章只完成：把主文件里的四个stage和post对应到职责。

开始前：已经分别理解事件、依赖、输出、构建与回写。

完成后：能顺着stage_0 → stage_3 → post解释主流程。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-33.svg)

## 先理解

先读整体骨架，接下来三章各追一份子文件。

### 按实际Job识别阶段

stage_0检测差异并关联PR；stage_1做检查；stage_2双架构构建；stage_3是UT与PreSmoke。

### post是后处理

它调用外部Action查询结果并回写。GitCode的stages/post不是GitHub可直接复制的字段。

### 注释与配置分别核对

原注释说PR更新不自动跑，配置仍保留特定路径触发。记录配置事实，实际触发再看平台运行。

## 按顺序做

### 1. 在终端读保存的主文件

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\msprof-ci-course-windows'
Get-Content -LiteralPath 'sources\PR-pipeline_full.yml' -Encoding UTF8 | Select-Object -First 100
```


预期：原样显示文件前100行，不会触发CI。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
<包含name、on、env、permissions与stages的配置文本>
```

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

### 2. 在原文地图找到四个stage

1. 打开原文地图。
2. 依次选择阶段区块，找到各阶段的jobs。
3. 最后选post区块，确认它负责查询和回写。

页面：#source/main


预期：能在原文中指出四个stage与post，不需要修改任何文件。

## 本章验收

能用一句话说明每个stage与post负责什么。

## 想一想

能把GitCode的stages原样贴进GitHub workflow吗？

不能；GitHub要用jobs与needs重新表达依赖。
