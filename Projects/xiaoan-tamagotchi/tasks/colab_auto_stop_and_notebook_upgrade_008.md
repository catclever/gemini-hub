---
id: colab_auto_stop_and_notebook_upgrade_008
title: 参数化 Colab 视觉加载、AI Horde 优先策略与定时退卡升级
status: completed
priority: high
tags:
- colab
- gdrive
- aihorde
- auto-stop
session: conversation://c8d37998-567f-4e8f-b8d0-ce906baff18e
---

# 参数化 Colab 视觉加载、AI Horde 优先策略与定时退卡升级

## 任务目标与背景
升级本地与 Google Drive 现存 Colab 启动器 (`colab_launch.py`、`orion_colab_launcher.ipynb`)：
1. 在 `orion_colab_launcher.ipynb` 表单中将视觉加载与 CPU 卸载参数化（`ENABLE_VISION`、`MMPROJ_CPU`，默认挂载 `mmproj` 到 CPU 省显存），并同步开放 `ENABLE_HORDE`、`MAX_RUN_HOURS`、`AUTO_STOP_AT`、`IDLE_STOP_MINUTES`、`AUTO_UNASSIGN_ON_STOP` 表单参数。
2. 在 `colab_launch.py` 实现高优先级策略：只要启用 Kobold AI Horde 挂机（`ENABLE_HORDE=True` 且 `HORDE_KEY` 非空），自动屏蔽所有定时与闲置下线计时器，保持持续挂机直到被 Colab 回收；仅当未开启挂机参数时，才按最大时长/每日定时/无请求闲置（不计 20s WSS 心跳）优雅退出并调用 `google.colab.runtime.unassign()` 释放实例。
3. 使用 Google Drive 原地更新 (`gdrive mutate update`) 同步升级云端 `orion_colab_launcher.ipynb` 与 `xiaoan_models/colab_launch.py`，保留原有链接与共享权限。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段进展与沙盒单测证据
- **Dev 子代理 (`4d0f1846-52c9-410f-84ab-57eabef4445c`) 交付完结**：完成 `colab_launch.py`、`colab_worker_bridge.py`、`tests/test_cloud_bridge.py` 及 `orion_colab_launcher.ipynb` 升级改造。
- **质量与功能验证（单测单次执行实测指标）**：
  - 命令：`PYTHONDONTWRITEBYTECODE=1 xiaoan_v2/cloud_bridge/.venv/bin/pytest -v -p no:cacheprovider xiaoan_v2/cloud_bridge/tests/test_cloud_bridge_task_colab_auto_stop_and_notebook_upgrade_008.py`
  - 实测结果：`12 passed, 1 warning in 1.52s`（exit code `0`；全覆盖 `MMPROJ_CPU`、`ENABLE_HORDE` 优先压制定时/闲置退卡、非挂机模式下 `MAX_RUN_HOURS`/`AUTO_STOP_AT`/`IDLE_STOP_MINUTES` 触发顺序先优雅停 `kobold_proc` 再调用 `google.colab.runtime.unassign()`、排除 20s 心跳干扰，及 `.ipynb` JSON + Cell 2 AST 编译校验）。

## 合并与 Google Drive 原地升级验收结论
1. **质量与功能验证（复用 Dev 沙盒单次单测实测指标）**：
   - 命令：`PYTHONDONTWRITEBYTECODE=1 xiaoan_v2/cloud_bridge/.venv/bin/pytest -v -p no:cacheprovider xiaoan_v2/cloud_bridge/tests/test_cloud_bridge_task_colab_auto_stop_and_notebook_upgrade_008.py`
   - 实测结果：`12 passed, 1 warning in 1.52s`（exit code `0`）。
2. **交付与环境流向**：
   - 本地源码合并完结：[colab_launch.py](file:///Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/cloud_bridge/colab_launch.py)、[colab_worker_bridge.py](file:///Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/cloud_bridge/colab_worker_bridge.py)、[test_cloud_bridge.py](file:///Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/cloud_bridge/tests/test_cloud_bridge.py)。
   - Google Drive 原地覆盖完成（保留原 ID 与权限）：
     - `orion_colab_launcher.ipynb` (`ID: 1ufqlMKLRMuM8gqYzW0Ot1_XCQFPGy6Y5`, `application/vnd.google.colaboratory`)
     - `xiaoan_models/colab_launch.py` (`ID: 1tHCtMRI6mgXJQ_bSUjjnCXWxDIoewHEz`, `text/x-python`)
