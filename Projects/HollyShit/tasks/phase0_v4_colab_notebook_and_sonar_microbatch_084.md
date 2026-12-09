---
id: phase0_v4_colab_notebook_and_sonar_microbatch_084
title: 构建 Phase 0 v4 Colab 训练笔记本并加固在线 SONAR 微批与 Parquet 自发现
status: completed
priority: high
tags:
- phase0-v4
- colab
- sonar
- muvera
session: c4922229-f5b6-4e5a-b901-ece4521cd349
---

# 构建 Phase 0 v4 Colab 训练笔记本并加固在线 SONAR 微批与 Parquet 自发现

## 任务目标与背景
基于 HollyShit_Phase0_v3.ipynb 与 HollyShit_Phase1_v2.ipynb 构建独立版 notebooks/HollyShit_Phase0_v4.ipynb（支持 online 默认实时第 6 师 SONAR+MUVERA 与 offline 7 路 .npz 双模式、#064 挂载硬门禁、#068/#069 云盘残损分块自愈及 13 项产物导出），并在 train_phase0_v4_cuda.py 中补充按长度排序的 --sonar_batch_size 微批编码与 Parquet 自动解析拉取。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（单次合并后全离线回归 + 结构保护校验）
- **测试命令**：
  ```bash
  HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase0_v4_hierarchical_god.py && HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_task_070_phase1_v2_colab_ready.py
  ```
- **实测结果**：两项测试套件均以退出码 `0` 通过，无跳过或放宽断言：
  - `tests/test_phase0_v4_hierarchical_god.py`：`[Test 1]`..`[Test 5]` 全量通过（`[Test 1]` `H ortho max_err=1.19e-07`, `P ortho max_err=4.77e-07`; `[Test 2]` role-swap separation passed; `[Test 3]` 40-step `init_loss=25.8108 -> final_loss=1.7714`; `[Test 4]` online/offline smoke & reload parity `max_diff=0.00e+00`; `[Test 5]` micro-batched SONAR+MUVERA `sonar_batch_size=3` vs `64` parity `max_diff=0.00e+00`, `--parquet_path ""` Drive auto-resolve, checkpoint prune/tie-breaker, and `HollyShit_Phase0_v4.ipynb` 8-cell structure/markers/Cell 6 order/AST passed）。
  - `tests/test_task_070_phase1_v2_colab_ready.py`：`Ran 6 tests in 0.858s` — `OK`（确认将 `resolve_or_fetch_parquet_path` 抽取至 `training/infra/colab_drive_guard.py` 对 Phase 1 v2 零回归）。
- **旧版保护与草稿清理核验**：
  - `git diff notebooks/HollyShit_Phase0_v3.ipynb notebooks/HollyShit_Phase1_v2.ipynb` 为空（`exit 0`）；
  - `find /Users/kael/workbench/HollyShit -maxdepth 4 -name "*_task_084*"` 返回空（已清理全部 5 个 `_task_084` 草稿及 4 个 `.pyc`；原文件备份保留在 conversation scratch `backups_task_084/`）。

### 2. 交付链路与发布前置提醒
- **已落地本地正式文件**：
  1. `notebooks/HollyShit_Phase0_v4.ipynb`（新建 8 格 Colab 训练笔记本）
  2. `training/infra/colab_drive_guard.py`（迁入共享 `resolve_or_fetch_parquet_path`）
  3. `training/train_phase1_charencoder_cuda.py`（改为复用共享 `resolve_or_fetch_parquet_path`）
  4. `training/train_phase0_v4_cuda.py`（新增 `--sonar_batch_size` 长度排序微批编码、`weights_only=False` `_torch_load_compat`、在线 Parquet 自发现与空 CLI 归一化）
  5. `tests/test_phase0_v4_hierarchical_god.py`（新增 `[Test 5]` 端到端校验）
- **待交付状态**：本地工作区修改（含 `#082` + `#083` + `#084`）尚未执行 `git commit` 与 `git push`；在 Google Colab 运行 `HollyShit_Phase0_v4.ipynb` Cell 3 拉取 `catclever/HollyShit` 前，需先完成提交并推送。

### Delivery Trace
- **Commit SHA**: `8eea137` (`feat(phase0-v4): add MUVERA+SONAR v4 pipeline, Colab notebook, and phase-prefixed repo layout (#082, #083, #084)`)
- **Push Target**: `origin/main` (`28b3c81..8eea137`)
- **Working Tree**: clean (submodules untouched)
