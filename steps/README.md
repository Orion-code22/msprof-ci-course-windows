# 全部36章

从第24章继续前，先打开本地index.html的“换电脑后继续”。

| 章节 | 本章唯一目标 |
| --- | --- |
| [01 · 读出YAML的层级](01/GUIDE.md) | 指出name、steps和run分别属于哪一层。 |
| [02 · 在GitHub创建仓库](02/GUIDE.md) | 亲手创建myprof-ci-02仓库。 |
| [03 · 把仓库克隆到本机](03/GUIDE.md) | 在终端进入刚创建的本地仓库。 |
| [04 · 创建并查看分支](04/GUIDE.md) | 建立lesson/first-change，并确认当前就在它上面。 |
| [05 · 保存一次本地提交](05/GUIDE.md) | 把README的一行修改保存为一个commit。 |
| [06 · 把分支推送到GitHub](06/GUIDE.md) | 让GitHub也出现lesson/first-change分支。 |
| [07 · 提出第一个PR](07/GUIDE.md) | 创建从lesson/first-change到main的Pull Request。 |
| [08 · 在网页合并PR](08/GUIDE.md) | 把第7章PR的修改合入远端main。 |
| [09 · 同步本机main](09/GUIDE.md) | 把已经合并的远端main拉回本机。 |
| [10 · 放入第一份workflow](10/GUIDE.md) | 在PR中触发只打印一句话的CI。 |
| [11 · 打开第一次CI日志](11/GUIDE.md) | 找到远端打印的hello from CI。 |
| [12 · 让CI执行仓库文件](12/GUIDE.md) | 让远端执行profiler.py并输出20。 |
| [13 · 理解失败并修复同一PR](13/GUIDE.md) | 观察退出码1怎样让CI失败，再恢复成功。 |
| [14 · 用env保存一个配置值](14/GUIDE.md) | 让两个地方使用同一个Python版本变量。 |
| [15 · 让一步把值交给下一步](15/GUIDE.md) | 通过Step output传递本次测试SHA。 |
| [16 · 加入第一个单元测试文件](16/GUIDE.md) | 让CI自动判断total的行为是否符合约定。 |
| [17 · 让任务等待上游成功](17/GUIDE.md) | 让build必须等待unit成功。 |
| [18 · 让文档改动跳过构建](18/GUIDE.md) | 用一个README改动验证need_build=no。 |
| [19 · 加一条Ruff质量检查](19/GUIDE.md) | 让quality Job检查源码规则。 |
| [20 · 把已有检查放进pre-commit](20/GUIDE.md) | 用一个hook调度已经跑过的Ruff。 |
| [21 · 构建一份Docker镜像](21/GUIDE.md) | 把已有测试环境保存成一个教学镜像。 |
| [22 · 启动容器运行已有测试](22/GUIDE.md) | 在镜像启动的容器内跑同一组UT。 |
| [23 · 真正编译一个C++程序](23/GUIDE.md) | 把summary.cpp编译为能输出20的程序。 |
| [24 · 把已有产物打成一个包](24/GUIDE.md) | 生成包含来源记录的package.tar.gz。 |
| [25 · 让GitHub保存构建包](25/GUIDE.md) | 在Actions运行里看到上传的制品。 |
| [26 · 让下游只使用上游的包](26/GUIDE.md) | 在新的Job里验证保存下来的构建包。 |
| [27 · 再增加一个ARM目标](27/GUIDE.md) | 对同一测试版本完成一次ARM构建与冒烟。 |
| [28 · 抽出一个可复用构建workflow](28/GUIDE.md) | 把两个build的相同实现移到build.yml。 |
| [29 · 先把评论接收器放到main](29/GUIDE.md) | 让默认分支具备issue_comment入口。 |
| [30 · 在真实PR评论compile](30/GUIDE.md) | 用一条评论取得正确PR编号和head。 |
| [31 · 让接收器回复一条确认](31/GUIDE.md) | 在同一个PR收到带head与运行链接的回复。 |
| [32 · 用统一入口调用已有动作](32/GUIDE.md) | 让test、build、smoke通过ci_entry.py路由到原命令。 |
| [33 · 读出msprof主文件的骨架](33/GUIDE.md) | 把主文件里的四个stage和post对应到职责。 |
| [34 · 沿构建子文件追到真实入口](34/GUIDE.md) | 从.build_mindstudio_job.yml追到实际产品构建。 |
| [35 · 找出原UT到底跑了什么](35/GUIDE.md) | 追到UT真正调用的测试入口与范围。 |
| [36 · 追踪原包怎样进入NPU冒烟](36/GUIDE.md) | 从ARM制品名追到.run安装与ST入口。 |
