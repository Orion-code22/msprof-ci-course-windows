# 11 打开第一次CI日志

本章只完成：找到远端打印的hello from CI。

开始前：第10章PR还开着，Mini CI已经开始。

完成后：能从PR走到hello Job的具体命令日志。

本地终端是Windows PowerShell；workflow中的run由远端Linux解释。

![本章知识图](../../assets/step-diagrams/step-11.svg)

## 先理解

看到一段配置和看到平台真的执行过，是两份不同证据。

### 一次运行里有Job和Step

先打开workflow run，再点hello Job，最后展开执行echo的步骤。

### 日志属于这次提交

核对运行关联的分支与提交。后面修复会产生新提交与新运行。

## 按顺序做

### 1. 从PR进入运行

1. 打开第10章PR。
2. 在Checks里选Mini CI；也可从仓库顶部Actions进入同一条运行。
3. 点击hello任务，再展开显示echo命令的步骤。

预期：看到hello from CI，并且运行状态为Success。

结果不同时：还在Queued或In progress时等待完成；完全没有记录时核对文件是否位于.github/workflows/ci.yml，以及PR目标是否为main。

### 2. 把验证过的workflow合入

1. 日志成功后，按第8章点击Merge pull request、Confirm merge。

预期：远端main现在已有第一份workflow。

结果不同时：先核对右上角账号是Orion-code22，以及地址中的仓库名是否正确。

## 本章验收

在远端Step日志看到hello from CI，并已把这个PR合入。

## 想一想

本机echo成功能代替这条远端日志吗？

不能；本章需要的是GitHub执行记录。
