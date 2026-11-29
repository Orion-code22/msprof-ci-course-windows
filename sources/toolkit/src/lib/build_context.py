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
构建上下文。

BuildContext 把华为云 CodeArts Build、本地调试、PR 构建和 PR UT 构建的环境变量
差异收敛成统一属性，供 BaseBuilder 和其它 job 模块读取。调用方只需要使用
BuildContext.create()，不需要知道当前运行环境来自云端还是本地。

实现分层：
  BuildContext               定义公共属性，并读取所有场景共用的字段。
  _HuaweiCloudBuildContext   读取 CodeArts Build 自动注入的变量。
  _DebugContext              提供本地调试默认值，默认 dry_run，避免误上传。

PR 场景约定：
  普通 PR 构建只验证构建是否通过，不上传 OBS。
  PR UT 构建只执行 build.py test。
  PR diff 相关字段（remote_url、target_branch、commit_id、gitcode_token）在两个
  子类中使用相同环境变量名，便于 BaseBuilder 复用同一套逻辑。
"""

import os
import tempfile
from pathlib import Path

from lib.env import timestamp as _timestamp
from lib.env import format_unified_timestamp as _format_unified_timestamp

# 华为云 CodeArts Build 平台自动注入的环境变量，用作场景识别标志。
_HUAWEI_CLOUD_MARKER = "CLOUD_BUILD_PROJECT_NAME"


class BuildContext:
    """
    统一的构建上下文接口，屏蔽不同来源的环境变量差异。

    通过 BuildContext.create() 工厂方法自动识别运行场景并返回对应实例。
    内部核心逻辑只依赖此接口，无需感知具体来源。

    子类应先初始化场景专属字段，再调用 super().__init__()。基类 __init__
    负责读取所有场景共用的字段：时间戳、归档子目录和 PR diff 所需信息。
    """

    # 子类专属字段（通过 __init__ 赋值，此处声明供类型检查器和文档使用）
    code_branch: str  # 待构建的代码分支
    version_no: str  # 制品版本号
    feature_name: str  # 特性名，非空时路由至对应 Fork 私仓配置
    work_dir: Path  # 构建根目录
    build_image: str  # 构建所用 Docker 镜像名
    dry_run: bool  # True 时跳过编译和正式上传，仅走流程
    obsutil_path: str | None  # obsutil 可执行文件路径；None 表示从 PATH 搜索
    is_pr: bool  # PR 构建：移文件代替 clone，构建后不归档
    is_pr_ut: bool  # PR UT 构建：构建步骤改为跑 UT，完成后直接返回
    pr_id: str  # PR 编号

    def __init__(self) -> None:
        # PR 差异检测所需字段。云端和本地调试都使用同名环境变量，便于复用逻辑。
        self.remote_url = os.environ.get("REMOTE_URL", "").strip()  # PR 目标仓库地址
        self.target_branch = os.environ.get("TARGET_BRANCH", "master").strip()  # PR 合并目标分支
        self.gitcode_token = os.environ.get("GITCODE_TOKEN", "").strip() or os.environ.get("gitcode_token", "").strip()  # gitcode 访问凭据
        self.commit_id = os.environ.get("COMMIT_ID", "").strip()  # PR 头部 commit SHA

        # 时间戳与归档子目录：云端和本地调试遵循同一套优先级。
        self.timestamp = _timestamp(
            os.environ.get("CLOUD_BUILD_TIMESTAMP")
        )  # 构建时间戳 yyyymmdd_HHMM（北京时间，精度到分钟）
        self.archive_subdir = (
            self._resolve_archive_subdir() or self.timestamp
        )  # OBS 归档路径子目录名，两者皆缺时兜底用 timestamp

    @staticmethod
    def create() -> "BuildContext":
        """根据运行环境自动选择上下文实现。

        判断依据：环境变量 CLOUD_BUILD_PROJECT_NAME 存在且非空时，视为在
        华为云 CodeArts Build 平台上运行，返回 _HuaweiCloudBuildContext；
        否则返回本地调试用的 _DebugContext。

        Returns:
            BuildContext 的具体实现实例。
        """
        if os.environ.get(_HUAWEI_CLOUD_MARKER):
            return _HuaweiCloudBuildContext()
        return _DebugContext()

    @staticmethod
    def _normalize_feature_name(raw: str) -> str:
        """归一化 feature_name。

        空串表示走开源主仓配置。上游平台常用 "NA" 或 "N/A" 表示未指定特性，
        这里统一转为空串，避免误路由到名为 NA 的 Fork 私仓配置。
        """
        value = (raw or "").strip()
        if value.upper() in ("NA", "N/A"):
            return ""
        return value

    @staticmethod
    def _resolve_archive_subdir() -> str:
        """解析 OBS 归档路径的时间戳/构建号子目录名。

        取值规则：
          1. unified_build_timestamp 存在时优先使用。它是 14 位紧凑时间戳
             YYYYMMDDHHMMSS，不是毫秒级 Unix 时间戳；解析后截断到分钟，输出
             YYYYMMDD_HHMM。
          2. 否则直接使用 BUILDNUMBER 原值，不做加工。

        两者都缺失时返回空字符串，由 __init__ 兜底为 timestamp。
        """
        unified = os.environ.get("unified_build_timestamp", "").strip()
        if unified:
            return _format_unified_timestamp(unified)
        return os.environ.get("BUILDNUMBER", "").strip()


class _HuaweiCloudBuildContext(BuildContext):
    """
    华为云 CodeArts Build 场景。
    环境变量由平台自动注入，CLOUD_BUILD_PROJECT_NAME 存在时生效。

    主要属性对应的平台环境变量：
        code_branch    ← code_branch              （默认 "master"）
        version_no     ← version_no               （默认 "1.0.0"）
        build_image    ← docker_image             （默认 "NULL"）
        timestamp      ← CLOUD_BUILD_TIMESTAMP    （毫秒级，无值时取当前时间）
        archive_subdir ← unified_build_timestamp（紧凑 YYYYMMDDHHMMSS，截断到分钟为 YYYYMMDD_HHMM）
                          优先，否则取 BUILDNUMBER 原值；皆缺时兜底用 timestamp
        feature_name   ← feature_name             （默认 ""，空表示主仓）
        is_pr          ← pr_id 存在且非空
        is_pr_ut       ← is_pr 且（CLOUD_BUILD_PROJECT_NAME 以 "UT_" 开头，
                          或 is_run_mindstudio_ut=true）
        commit_id      ← COMMIT_ID                （默认 ""；PR 头部 commit SHA）

    work_dir：
        无论普通构建还是 PR 构建，上级系统都是先将代码（PR 场景）或仅
        工作区骨架（普通场景）放入工作区根目录，再 git clone MindStudio-CI
        并 cd 进入执行，此时 cwd = <workspace>/MindStudio-CI/，
        被构建的代码在其父级，因此 work_dir 统一取 cwd.parent。
    """

    def __init__(self):
        self.code_branch = os.environ.get("code_branch", "master")
        self.version_no = os.environ.get("version_no", "1.0.0")
        self.build_image = os.environ.get("docker_image", "NULL")
        self.dry_run = False
        self.obsutil_path = None  # 华为云环境 obsutil 在 PATH 中，无需指定

        self.pr_id = os.environ.get("pr_id", "").strip()
        self.is_pr = bool(self.pr_id)
        self.is_pr_ut = self.is_pr and (
            os.environ.get(_HUAWEI_CLOUD_MARKER, "").upper().startswith("UT_")
            or os.environ.get("is_run_mindstudio_ut", "").strip().lower() == "true"
        )
        # 云端从 MindStudio-CI/ 子目录启动，cwd 在构建期间保持不变；
        # 被构建仓的工作区根目录因此是 cwd 的父目录。
        self.work_dir = Path.cwd().parent
        self.feature_name = self._normalize_feature_name(os.environ.get("feature_name", ""))

        # 初始化两个子类共享的字段（timestamp/archive_subdir/PR 差异检测字段）
        super().__init__()


class _DebugContext(BuildContext):
    """
    本地手工调试场景，CLOUD_BUILD_PROJECT_NAME 不存在时生效。

    dry_run 默认开启，目的是允许开发者在没有 OBS 凭据、没有云端工作区结构的
    情况下验证流程，同时避免误触发正式上传。

    各属性的来源与默认值：
        code_branch    ← code_branch        （默认 "master"）
        version_no     ← version_no         （默认 "0.0.0-dev"，区别于正式版本）
        build_image    ← docker_image       （默认 "local"）
        dry_run        ← CI_DRY_RUN         （默认 "1" 即开启，防止本地误触发真实构建）
        timestamp      ← CLOUD_BUILD_TIMESTAMP（同云端逻辑）
        archive_subdir ← unified_build_timestamp / BUILDNUMBER（同云端逻辑，皆缺时用 timestamp）
        feature_name   ← CI_FEATURE_NAME    （默认 ""，本地模拟特性分支时设置）
        work_dir       ← BUILD_WORKSPACE    （默认系统临时目录下的 build_debug/，
                          跨 Windows/Linux 都是有效路径；目录不存在时自动创建，
                          确保未设置该变量也能直接跑通本地调试）
        obsutil_path   ← OBSUTIL_PATH       （需指向有效文件，否则视为未设置）
        is_pr          ← CI_PR=1            （默认 False，本地模拟 PR 场景时设置）
        is_pr_ut       ← CI_PR_UT=1         （默认 False，本地模拟 PR UT 场景时设置）
        commit_id      ← COMMIT_ID          （默认 ""）
    """

    def __init__(self):
        self.code_branch = os.environ.get("code_branch", "master")
        self.version_no = os.environ.get("version_no", "0.0.0-dev")
        self.build_image = os.environ.get("docker_image", "local")
        # 调试模式默认开启 dry_run，避免在本地环境误触发真实构建
        self.dry_run = os.environ.get("CI_DRY_RUN", "1").strip() == "1"

        explicit = os.environ.get("OBSUTIL_PATH", "").strip()
        # 仅当 OBSUTIL_PATH 指向真实存在的文件时才使用，否则退回到 PATH 搜索
        self.obsutil_path = explicit if explicit and Path(explicit).is_file() else None

        default_workspace = str(Path(tempfile.gettempdir()) / "build_debug")
        self.work_dir = Path(os.environ.get("BUILD_WORKSPACE", default_workspace).strip())
        # 本地调试场景下没有上级系统预先创建工作区，自动建好，
        # 避免 clone_repo 等步骤因 cwd 不存在直接报 FileNotFoundError。
        self.work_dir.mkdir(parents=True, exist_ok=True)

        self.pr_id = os.environ.get("CI_PR_ID", "").strip()
        self.is_pr = os.environ.get("CI_PR", "0").strip() == "1"
        self.is_pr_ut = self.is_pr and os.environ.get("CI_PR_UT", "0").strip() == "1"

        self.feature_name = self._normalize_feature_name(os.environ.get("CI_FEATURE_NAME", ""))

        # 初始化两个子类共享的字段（timestamp/archive_subdir/PR 差异检测字段）
        super().__init__()
