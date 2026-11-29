# 02 在GitHub创建仓库

本章只完成：亲手创建myprof-ci-02仓库。

开始前：浏览器登录Orion-code22。本次从第24章继续时，复用已有myprof-ci-02，不重新创建。

完成后：GitHub上出现一个含README.md的main分支。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-02.svg)

## 先理解

本章保留从零创建仓库的过程，供回看；你已有的练习仓库不需要再建。

### 仓库是什么

它保存项目文件和提交历史。本章只建一个空起点，暂时不放workflow。

### main是什么

main是本课程的主分支。勾选README会产生起始文件与第一次提交。

## 按顺序做

### 1. 打开创建仓库页面

1. 确认右上角账号为Orion-code22。
2. 点击右上角“+” → New repository；也可以用本步骤的页面入口直接打开同一表单。

页面：https://github.com/new


预期：看到Create a new repository表单。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 2. 填写并创建

1. Owner选择Orion-code22。
2. Repository name填myprof-ci-02。
3. Choose visibility选择Public。
4. 启用Add README；.gitignore与License暂时保持默认。
5. 点击Create repository。

预期：进入新仓库主页；分支框显示main，文件列表有README.md。

结果不同时：提示仓库名已存在时，先打开现有仓库核对；不要反复点击创建。

## 本章验收

地址是github.com/Orion-code22/myprof-ci-02，且能看到main和README.md。

## 想一想

这时本机是否已经有这个仓库？

还没有。下一章的clone才会取得本机副本。
