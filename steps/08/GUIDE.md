# 08 在网页合并PR

本章只完成：把第7章PR的修改合入远端main。

开始前：README的PR仍为Open。

完成后：PR变成Merged，远端main出现新增文字。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-08.svg)

## 先理解

合并才让主线接受候选修改；创建PR与完成合并是两个时刻。

### 先核对差异

进入Files changed看一遍，确认仍只有你准备合入的那一行。

### 确认合并是一次明确操作

Merge pull request打开确认区，Confirm merge才执行合并。

## 按顺序做

### 1. 查看PR差异

1. 仓库Pull requests里打开上一章PR。
2. 点击Files changed，核对README新增行。
3. 回到Conversation标签。

页面：https://github.com/Orion-code22/myprof-ci-02/pulls


预期：差异与第5章修改一致。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

### 2. 完成合并

1. 滚到PR底部，点击Merge pull request。
2. 在展开的确认区点击Confirm merge。
3. 看到Merged后，回到仓库Code页，分支选择main并打开README。

预期：PR显示Merged，main的README有“我的第一次CI练习。”。

结果不同时：合并按钮不可用时先看按钮上方提示：PR是否已合并、是否有冲突、当前账号是否有写权限；不要点Close pull request替代合并。

## 本章验收

远端main的README有新增行，PR状态为Merged。

## 想一想

网页合并后，本机main会立即同步吗？

不会，本机还需要拉取；这正是下一章的目标。
