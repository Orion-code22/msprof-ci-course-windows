# 07 提出第一个PR

本章只完成：创建从lesson/first-change到main的Pull Request。

开始前：GitHub上已有这个练习分支。

完成后：出现Open状态的PR，改动只有README这一行。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-07.svg)

## 先理解

PR把候选修改展示出来，供合并前检查。

### base是要改进的主线

本例base选择main，表示希望把改动合进main。

### compare是携带修改的分支

compare选择lesson/first-change；合并方向是compare → base。

## 按顺序做

### 1. 选择合并方向

1. 仓库顶部点击Pull requests。
2. 点击New pull request。
3. base选main，compare选lesson/first-change。
4. 看下方diff，确认只增加README的一行。

页面：https://github.com/Orion-code22/myprof-ci-02/pulls


预期：比较页的方向是main ← lesson/first-change。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 2. 创建PR

1. 点击Create pull request。
2. Title填写“我的第一次README修改”。
3. 正文写“给README增加一行练习说明”。
4. 点击表单下方Create pull request。

页面：https://github.com/Orion-code22/myprof-ci-02/compare/main...lesson/first-change?expand=1


预期：进入一个Open状态的PR，记住它的编号。此时还没配置CI，没有Checks任务是正常的。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

PR为Open，Files changed中只有README的预期修改。

## 想一想

PR创建后，main已经包含修改了吗？

还没有，需要下一章明确合并。
