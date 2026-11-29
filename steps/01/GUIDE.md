# 01 读出YAML的层级

本章只完成：指出name、steps和run分别属于哪一层。

开始前：只需要本地教程。

完成后：能把一小段YAML读成“字段、列表、字符串”。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-01.svg)

## 先理解

后面每份workflow都用这种结构；现在先不执行它。

### 冒号连接字段和值

name: first-ci表示name字段的值是first-ci。冒号后留一个空格。

### 缩进与短横线表达关系

steps下的短横线开始一个列表元素；元素内的name和run属于这一步。统一用空格缩进。

### 竖线保存多行文字

run: |把下面两行保存成一个字符串。文件中写了echo，还需要执行平台去运行它。

## 按顺序做

### 1. 在 PowerShell 查看本地 YAML

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\msprof-ci-course-windows'
Get-Content -LiteralPath 'D:\CI\msprof-ci-course-windows\assets\examples\structure.yml' -Encoding UTF8
```


预期：原样显示配置，包括两行echo；这里没有执行echo。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
name: first-ci
steps:
  - name: say hello
    run: |
      echo first
      echo second
```

结果不同时：先进入命令指定的目录，确认对应文件已在本地。

## 本章验收

在文件中指出steps是列表，run是其中一步的多行字符串。

## 想一想

cat打印出了echo，是否执行了echo？

没有。cat只显示文件内容。
