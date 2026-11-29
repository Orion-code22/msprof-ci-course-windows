# 04 创建并查看分支

本章只完成：建立lesson/first-change，并确认当前就在它上面。

开始前：本机已有main分支。

完成后：当前分支变成lesson/first-change，main仍保留。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-04.svg)

## 先理解

分支让你先独立修改，再通过PR把修改合回main。

### 创建与切换同时完成

git switch -c NAME会创建分支并切换过去。

### 星号表示当前分支

git branch列出本地分支；星号*所在行就是当前分支。这个分支还没有推到GitHub。

## 按顺序做

### 1. 创建分支并核对

本机 PowerShell

```powershell
$ErrorActionPreference = 'Stop'
Set-Location 'D:\CI\myprof-ci-02'
git switch -c lesson/first-change
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
git branch --show-current
if ($LASTEXITCODE -ne 0) { throw '上一条程序返回非零，请先查看错误。' }
```


预期：列表有main与lesson/first-change；星号在lesson/first-change，最后一行也是该名称。

输出示意，以实际编号、架构、SHA与耗时为准：

```text
* lesson/first-change
  main
lesson/first-change
```

结果不同时：提示分支已存在时，改用git switch lesson/first-change回到它，再运行查看命令。

## 本章验收

git branch --show-current输出lesson/first-change。

## 想一想

只创建本地分支后，GitHub会马上出现它吗？

不会，还要到第6章push。
