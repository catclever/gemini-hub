---
id: 整理_experiments_主题实验目录并消除_modeltraining_对_evals_的反向依赖倒挂_108
title: 整理 experiments 主题实验目录并消除 model/training 对 evals 的反向依赖倒挂
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 整理 experiments 主题实验目录并消除 model/training 对 evals 的反向依赖倒挂

## 任务目标与背景
按用户确认的目录边界完成两项治理工作：
1. **消除主干对 `evals/` 的反向依赖倒挂**：
   - 将 `model/phase5_v6_reasoning_deltanet.py`、`training/train_phase4_v43_simplex_1p6m_cuda.py`、`training/train_phase5_v5_right_brain_cuda.py` 从 `evals/verify_phase4_*` 导入的所有共用基础函数（如 `load_frozen_phase1_v3_encoder`, `resolve_device`, `set_seed`, `get_amp_context`, `_sync_if_cuda`, `_move_state_to_cpu`, `_cosine_lr`, `load_corpus_splits`, `pack_id_sequences`, `apply_pure_zgod_cavity_augmentation`, `pack_real_active_ctx_ids`, `char_bigram_f1`, `non_stutter_rate`, `evaluate_v4_scorecard` 等）抽离到 `training/infra/bicameral_runtime_utils.py`；
   - 更新上述 `model/` 与 `training/` 主干文件改为单向导入 `training.infra.bicameral_runtime_utils`，确保 `rg -n "from evals\.|import evals\." model/ training/` 为 **0 匹配**；
   - 保留在 `evals/` 原地的正式验收/Notebook 依赖脚本同步改为从 `training.infra.bicameral_runtime_utils` re-export 这些共用函数，避免代码重复且保证既有 Notebook 与历史单测 100% 兼容。
2. **按主题建立 `experiments/` 并迁入纯粹实验脚本与产物**：
   - 留在 `evals/` 原地：正式毕业验收与正式 Notebook 依赖脚本（`verify_phase0_v3_ab.py`, `verify_phase0_v4_showcase.py`, `verify_phase1_v3_showcase.py`, `diagnose_left_brain_attractor_robustness.py`, `verify_phase4_v3_holographic_50k.py`, `verify_phase4_v3_cplus_50k.py`, `verify_phase4_v4_anchor_50k.py`, `verify_phase4_v42_pure_zgod_50k.py`, `verify_phase4_v43_50k.py`）；
   - 按主题迁入 `experiments/`（附 `experiments/README.md` 与 `experiments/phase5_v6_reasoning/README.md`）：
     - `experiments/phase4_plan_b_and_v35/`：`verify_plan_b_broca_left_brain.py`, `verify_plan_b_wave_flow.py`, `verify_phase4_v35_bidir_50k.py`（同步更新相关测试及 fallback 导入）；
     - `experiments/phase5_v5_right_brain/`：`verify_phase5_v5_pure_zgod_right_brain.py`；
     - `experiments/phase5_v6_reasoning/`：`verify_reasoning_ablation.py`（原 `evals/verify_phase5_v6_reasoning_ablation.py`）、`probe_zero_param_baselines.py`、`probe_left_brain_tolerance.py`、`results/`（`r1_3arm_ablation_104/`, `r2_linear_ablation_105/`, `probe_a_left_brain_107/`），同步更新 `tests/test_phase5_v6_reasoning_deltanet.py`。
3. 跑通所有受影响单元测试并验证零倒挂依赖。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（双轨实证）
- **零倒挂依赖检查**：`rg -n "from evals\.|import evals\." model/ training/` 返回 **0 匹配**（`ZERO_INVERTED_EVALS_IMPORTS_OK`）。`training/infra/bicameral_runtime_utils.py` 无任何 `evals/` 或 `experiments/` 反向引用。
- **合并后 12 套受影响单元测试（单次执行）**：
  - 命令：`.venv/bin/python -m unittest tests/test_phase5_v6_reasoning_deltanet.py tests/test_verify_phase4_v35_bidir_50k.py tests/test_plan_b_wave_flow.py tests/test_plan_b_broca_left_brain.py tests/test_train_phase4_v43_simplex_1p6m.py tests/test_train_phase5_v5_right_brain.py tests/test_verify_phase4_v3_holographic_50k.py tests/test_verify_phase4_v3_cplus_50k.py tests/test_verify_phase4_v4_anchor_50k.py tests/test_verify_phase4_v42_pure_zgod_50k.py tests/test_verify_phase4_v43_50k.py tests/test_phase2_phase4_v3_notebook.py`
  - 结果：**`Ran 47 tests in 54.590s — OK`**（`0 failures, 0 errors, 0 skipped`）。

### 2. 交付跟踪
- **新建共享基础设施**：`training/infra/bicameral_runtime_utils.py`（52 个共用运行时/加载器/语料打包/3 轴打分工具函数）。
- **消除反向依赖（3 个主干文件）**：`model/phase5_v6_reasoning_deltanet.py`、`training/train_phase4_v43_simplex_1p6m_cuda.py`、`training/train_phase5_v5_right_brain_cuda.py`。
- **正式 `evals/` 原地保留并改为 re-export**：`evals/verify_phase0_*`, `evals/verify_phase1_*`, `evals/diagnose_*`, `evals/verify_phase4_v3_holographic_50k.py`, `evals/verify_phase4_v3_cplus_50k.py`, `evals/verify_phase4_v4_anchor_50k.py`, `evals/verify_phase4_v42_pure_zgod_50k.py`, `evals/verify_phase4_v43_50k.py`。
- **纯粹实验按主题迁入 `experiments/`**：
  - `experiments/README.md`
  - `experiments/phase4_plan_b_and_v35/`（`verify_plan_b_broca_left_brain.py`, `verify_plan_b_wave_flow.py`, `verify_phase4_v35_bidir_50k.py`）
  - `experiments/phase5_v5_right_brain/`（`verify_phase5_v5_pure_zgod_right_brain.py`）
  - `experiments/phase5_v6_reasoning/`（`README.md`, `verify_reasoning_ablation.py`, `probe_zero_param_baselines.py`, `probe_left_brain_tolerance.py`, `results/` 三轮全量产物）
- **旧 `evals/` 中 5 个纯实验文件已移除**，对应 4 个测试文件已更新导入。
- 本地未 `git commit`，待用户确认验收后决定提交/推送。
