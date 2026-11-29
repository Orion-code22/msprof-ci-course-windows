# Windows版实际验证

2026-11-29 Asia/Shanghai

[真实成功运行](https://github.com/Orion-code22/msprof-ci-course-windows/actions/runs/46272415630)，测试提交：`7a2c45e883955a6b68370d15eb82ae84a94befcf`。8个任务全部成功。

## 实际执行

- Windows PowerShell 5.1与PowerShell 7：全部本机命令块通过原生语法解析，实际执行Git往返及第23、24、26、32章关键命令。
- 两种Windows Shell实际运行4个UT、MSVC编译、Windows归档、隔离目录冒烟与pre-commit。
- 真实Windows Chrome离线检查36章、36张SVG、3张AI图、复制、搜索、进度、增量/完整文件、原文地图与390px布局。
- 45份累计示例workflow及2份教材验证workflow通过actionlint，章节引用按独立项目解析；未执行ShellCheck。
- Linux Runner实际运行Docker例子与UT，真实x86和ARM分别编译、上传及下载制品冒烟；两份清单的测试SHA相同。
- 接续保护检查通过：不提前加入第24章文件，不覆盖未提交或未知后续修改，不提交、推送或改写练习历史。
- 独立Windows执行步骤已包含检测、缺项安装、虚拟环境、MSVC初始化、克隆与验收；安装命令块在两种PowerShell中通过语法解析，安装器仍需现场执行。

## 原生Windows结果

- Desktop 5.1.20348.5773：解析104个命令块并完成关键本地操作。
- Core 7.6.10：解析104个命令块并完成关键本地操作。

## 两份Linux制品

- `mini-ARM64-46272415630-1`：aarch64，来源SHA `7a2c45e883955a6b68370d15eb82ae84a94befcf`，文件SHA256 `4b4a882e0b8a1c1aaa42ff275df4de9637429e3def761c99448edaf19019f721`。
- `mini-X64-46272415630-1`：x86_64，来源SHA `7a2c45e883955a6b68370d15eb82ae84a94befcf`，文件SHA256 `aaac82538bf5cb7a93ea6e3b95cf07655159bcfd40dbe11eb9c42ac0df9527a9`。

## 发生过的修正

首次运行两种Windows Shell与Windows浏览器通过，静态校验器把章节复用引用误当作教材根目录引用而失败；修正为逐章独立项目解析后，完整运行通过。未放宽或跳过引用校验。

## 未覆盖范围

- 公司电脑的安装、权限、重启、联网与GitHub登录由现场检查；Runner通过不代表已安装公司环境。
- Git往返使用隔离本地bare服务器；未替学习者在myprof-ci-02创建PR或完成第24章。
- 未触发新的compile评论实验、正式msprof流水线或NPU系统测试。

结果JSON保留Windows原始测试摘要、浏览器摘要、制品清单与各任务链接。Mac本地可移植测试不计作Windows验证。
