#!/usr/bin/env bash
set -euo pipefail

# build.sh 是 CI 调用单工具构建的最外层入口。它只负责准备稳定的 shell/Python
# 运行环境，然后把实际调度交给 src/build_one_tool.py。
#
# 用法：
#   ./build.sh <tool_name>
#
# tool_name 可以是普通工具（走 BaseBuilder 通用构建），也可以是伪工具/专属 job
# （如 docs、end、publish），具体路由由 build_one_tool.py 处理。

# 解析脚本所在目录，后续所有 Python 入口都用绝对路径调用，避免调用方 cwd 变化
# 导致 import 或配置路径解析漂移。
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Python 日志实时输出，避免 CI 页面长时间看不到构建进展。
export PYTHONUNBUFFERED=1

# uv 默认会尝试硬链接缓存文件。容器、挂载盘或 CI 缓存跨文件系统时硬链接可能失败，
# 这里统一改为 copy，减少无意义告警。
export UV_LINK_MODE=copy

# 构建镜像实际提供 C.UTF-8。部分平台会注入 en_US.utf8，但镜像内未必生成该 locale，
# 会导致 bash 子进程反复打印 "setlocale: LC_ALL: cannot change locale"。
# 统一覆盖为 C.UTF-8，保证 Python、shell 和工具输出都使用 UTF-8。
export LC_ALL=C.UTF-8
export LANG=C.UTF-8
export LANGUAGE=C.UTF-8

# 框架要求 Python >= 3.10（见 pyproject.toml），但镜像默认 python3 为 3.9，3.11 仅在
# 交互式 shell 下由 /etc/profile.d/z_python311.sh 自动激活。非交互调用（如
# `docker exec ... bash -c '...'`）不触发激活，PATH 仍指向 3.9，会让 build_one_tool.py
# 中 `tuple | None` 等 3.10+ 语法报错。故此处不依赖 shell 环境显式选定解释器：
# 有 use-python 时强制切到 3.11；否则（本机调试等）校验当前 python3 版本是否满足要求。
if command -v use-python >/dev/null 2>&1; then
    # 构建镜像内路径：use-python 会临时选择指定 Python 版本执行后续命令。
    PYTHON=(use-python 3.11 python3)
else
    # 本地调试路径：没有 use-python 时直接检查当前 python3 是否满足框架语法要求。
    if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
        echo "[build.sh] error: python3 ($(python3 --version 2>&1)) is too old, this framework requires Python >= 3.10" >&2
        exit 1
    fi
    PYTHON=(python3)
fi

# 先打印 banner 和环境快照。该脚本只做诊断输出，失败会由 set -e 暴露出来，
# 便于尽早发现 Python/import 环境问题。
"${PYTHON[@]}" "${SCRIPT_DIR}/src/lib/print_banner.py" "${1:-}"

# build_one_tool.py 是真正的任务路由入口；exec 让它接管当前进程，退出码原样返回给 CI。
echo "[build.sh] starting build_one_tool: $*"
"${PYTHON[@]}" --version
exec "${PYTHON[@]}" "${SCRIPT_DIR}/src/build_one_tool.py" "$@"
