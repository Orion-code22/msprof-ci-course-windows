# Windows CI 实操教程 · 从第24章开始

这是独立的 Windows 教材。全部36章、HTML、SVG、AI概念图、完整示例和原workflow对照都在这个仓库中。现有Mac教材与练习目录保持不变。

[最新真实验证](https://github.com/Orion-code22/msprof-ci-course-windows/actions/runs/46272415630)的8个任务全部成功，包含两种PowerShell、Windows Chrome、Linux x86与ARM。安装步骤的命令已在两种PowerShell中解析检查；公司电脑上的实际安装仍需现场执行。详细范围见[验证记录](validation/REPORT.md)。

## 明天怎么用

1. 点本仓库绿色 **Code → Download ZIP**。
2. 解压，把最外层教材文件夹改名为 **msprof-ci-course-windows**，放到 **D:\CI**。不要只拖出index.html。
3. 确认 `D:\CI\msprof-ci-course-windows\index.html` 存在，双击打开。课件离线可读，GitHub、依赖安装和镜像下载需要联网。
4. 把 [WINDOWS_EXECUTION_STEPS.md](WINDOWS_EXECUTION_STEPS.md) 交给公司电脑上的Codex，按检测、安装、配置、验收的顺序执行；[安装任务说明](WINDOWS_SETUP_FOR_CODEX.md)补充范围与要求。
5. 在HTML首页点 **从第24章开始**。先完成换电脑接续，只验收前23章的UT和编译，再亲手学习第24章打包。

教材目录：`D:\CI\msprof-ci-course-windows`。

练习目录：`D:\CI\myprof-ci-02`，继续克隆你已有的 [Orion-code22/myprof-ci-02](https://github.com/Orion-code22/myprof-ci-02)。不另建练习库，不覆盖或重写之前的Git历史。

## 内容怎样组织

- [全部36章](steps/README.md)：前23章也有完整Windows说明，供回看，不要求重做旧PR。
- `steps/01`～`steps/36`：每章累计快照；只按课件列出的Copy-Item放入练习目录。
- `sources`：msprof四份原workflow、工具包讲解源码、版本依据与原许可证。
- `tools/resume.py`：检查已有练习库，仅迁移已知兼容文件；不自动提交、推送、合并或提前加入后续章节程序。
- `validation/REPORT.md`：实际验证范围和真实GitHub运行链接。

GitHub只执行根目录的教材验证workflow。steps中的workflow是教学资料，不会同时自动运行。练习PR只在myprof-ci-02里逐章执行。

明天可以直接对Codex说：**“请读取教材根目录WINDOWS_EXECUTION_STEPS.md，逐步配置Windows并验收，保留已有仓库，停在第23章结束，不替我完成第24章或提交PR。”**

本机命令是PowerShell，兼容Windows PowerShell 5.1和PowerShell 7；云端主线是Linux及真实ARM Runner。Windows包与Linux包分别生成、分别验证，不能互换二进制文件。

Python虚拟环境在Windows现场新建，不随教材分发。无需前端工具链、在线字体或CDN。系统工具可安装在官方默认目录，项目与虚拟环境统一位于D盘。

第33～36章回到msprof原文件；正式msprof构建和NPU系统测试需要其标准环境与硬件，本教材不会触发它们。
