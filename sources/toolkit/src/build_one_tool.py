#!/usr/bin/python3
# -*- coding: utf-8 -*-
# -------------------------------------------------------------------------
# This file is part of the MindStudio project.
# Copyright (c) 2025 Huawei Technologies Co.,Ltd.
#
# MindStudio is licensed under Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
#
#          http://license.coscl.org.cn/MulanPSL2
#
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
# EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
# MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
# See the Mulan PSL v2 for more details.
# -------------------------------------------------------------------------
"""
单工具构建入口。

build_one_tool.py 是 CI 流水线调度某一个工具或伪工具的入口。它只负责“找配置、
找 job、调用 job”，具体构建、发布、文档同步等业务逻辑放在 jobs/ 或 BaseBuilder 中。

调度流程：
  1. 创建 BuildContext，识别云端/本地、PR、dry-run、feature_name 等运行上下文。
  2. 根据 feature_name 加载主配置或特性配置。
  3. 在 src/jobs/ 目录树里查找工具专属 job。
  4. 找到专属 job 时动态导入并调用 module.run(tool_name, config, ctx)。
  5. 未找到专属 job 时使用 jobs.build.base.BaseBuilder 的通用构建流程。

配置路由：
  feature_name 为空       config/tools_config.yaml
  feature_name = "foo"    config/tools_config_foo.yaml

专属 job 目录约定：
  src/jobs/<category>/<category>_<tool_name>/<tool_name>.py

例如 tool_name=end 时，模块路径为 jobs.build.build_end.end。
命令行用法：python build_one_tool.py <tool_name>
"""

import importlib
import sys
from pathlib import Path

import yaml

# src/ 目录路径。route() 会将其加入 sys.path，确保 jobs.* 和 lib.* 可被直接 import。
_SRC_DIR = str(Path(__file__).parent)

# jobs 根目录。专属 job 按 <category>/<category>_<tool_name>/ 两级组织。
_JOBS_DIR = Path(__file__).parent / "jobs"


def find_job(tool_name: str) -> tuple | None:
    """在 src/jobs/ 下搜索工具专属 job 目录。

    搜索方式：
      遍历 jobs/ 下每个 category 子目录，查找名为 <category>_<tool_name> 的目录。
      找到后返回 category 和 job 目录名；未找到返回 None，由 route() 降级到
      BaseBuilder 通用流程。

    本函数只验证目录存在，不 import 模块，也不检查 <tool_name>.py 是否存在；
    import 错误由 route() 暴露，便于定位目录存在但模块缺失或模块内部报错的问题。

    Args:
        tool_name: 工具名或伪工具名，例如 "mskl"、"publish"、"end"。

    Returns:
        (category, job_dir_name) 元组，例如 ("build", "build_publish")；
        未找到时返回 None。
    """
    for category_dir in sorted(_JOBS_DIR.iterdir()):
        if not category_dir.is_dir():
            continue
        job_dir = category_dir / f"{category_dir.name}_{tool_name}"
        if job_dir.is_dir():
            return category_dir.name, f"{category_dir.name}_{tool_name}"
    return None


def load_config(tool_name: str, feature_name: str = "") -> dict:
    """加载全局配置和当前工具配置。

    配置路由规则：
        feature_name 为空  →  config/tools_config.yaml          （开源主仓）
        feature_name 非空  →  config/tools_config_{feature_name}.yaml  （特性 Fork 私仓）

    返回的字典始终包含两个键：
        "global"  全局共享配置，如 OBS bucket、路径前缀、endpoint。
        "tool"    当前工具或伪工具配置，如 repo_url、build_args、build_python_version。

    对 end、publish、docs 这类伪工具，YAML 中通常仍有对应顶级配置节，哪怕内容为空。

    Args:
        tool_name:    工具名称，必须在 YAML 中存在对应顶级键。
        feature_name: 特性名，为空时使用主配置，非空时路由到对应特性配置文件。

    Returns:
        {"global": {...}, "tool": {...}} 形式的配置字典。

    Raises:
        KeyError: tool_name 或 global 在 YAML 中不存在时由字典访问触发。
        FileNotFoundError: feature_name 对应配置文件不存在时抛出。
    """
    file_name = f"tools_config_{feature_name}.yaml" if feature_name else "tools_config.yaml"
    config_path = Path(__file__).parent.parent / "config" / file_name
    with open(config_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return {
        "global": raw["global"],
        "tool": raw[tool_name],
    }


def route(tool_name: str) -> None:
    """调度构建任务：有专属 job 模块则用它，否则降级为 BaseBuilder 通用流程。

    执行顺序：
        1. 确保 src/ 在 sys.path 中，使 jobs.* / lib.* 包可被正确导入。
        2. 创建 BuildContext，并用 ctx.feature_name 选择配置文件。
        3. 查找工具专属 job。
        4. 有专属 job 时动态 import 对应模块并调用 module.run()。
        5. 没有专属 job 时实例化 BaseBuilder，适用于无需自定义行为的普通工具。

    专属 job 模块必须暴露统一入口：
        run(tool_name: str, config: dict, ctx=None) -> None

    Args:
        tool_name: 工具名称，例如 "mskl" 或 "msopmodeling"。
    """
    if _SRC_DIR not in sys.path:
        sys.path.insert(0, _SRC_DIR)

    # BuildContext 需要在 load_config 之前创建，因为 feature_name 决定读取哪个配置文件。
    from lib.build_context import BuildContext

    ctx = BuildContext.create()
    config = load_config(tool_name, ctx.feature_name)
    job = find_job(tool_name)

    if job is None:
        # 无专属 job 模块：使用 BaseBuilder 通用构建流程。大多数普通工具只需配置
        # tools_config.yaml，不需要在 jobs/ 下新增目录。
        from jobs.build.base import BaseBuilder

        BaseBuilder(tool_name, config, ctx).run()
        return

    category, job_name = job
    # 目录约定保证模块路径可由 category、job_name 和 tool_name 拼出。
    # importlib 会暴露模块缺失或模块内导入失败，便于配置错误尽早失败。
    module_path = f"jobs.{category}.{job_name}.{tool_name}"
    module = importlib.import_module(module_path)
    module.run(tool_name, config, ctx)


if __name__ == "__main__":
    # 命令行入口只接受一个参数：工具名或伪工具名。参数合法性由 load_config/find_job
    # 在后续流程中统一校验并报错。
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <tool_name>", file=sys.stderr)
        sys.exit(1)
    route(sys.argv[1])
