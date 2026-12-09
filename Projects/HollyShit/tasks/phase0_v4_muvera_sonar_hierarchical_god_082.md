---
id: phase0_v4_muvera_sonar_hierarchical_god_082
title: 实现独立版 Phase 0 v4 (MUVERA 零参分桶 + SONAR 第六师 + 双向全息折叠/解包 z_god)
status: completed
priority: high
tags:
- phase0-v4
- muvera
- sonar
- z-god
session: conversation://c4922229-f5b6-4e5a-b901-ece4521cd349
---

# 实现独立版 Phase 0 v4 (MUVERA 零参分桶 + SONAR 第六师 + 双向全息折叠/解包 z_god)

## 任务目标与背景
Implement standalone Phase 0 v4 without touching any existing Phase 0 v3 or dataloader files:
1. `model/god_encoder_v4_cuda.py`: `MuveraBucketTargets`, deterministic QR-orthonormal `FixedMuveraSimHashPartitionerCUDA` (MPS-safe one_hot+einsum aggregation, 2D `(B, 2112)` pack/unpack), `FrozenSonarOnlineTeacherCUDA` (`cointegrated/SONAR_200_text_encoder`, `zho_Hans`), holographic non-sliced `HierarchicalGodEncoderV4CUDA`, zero-skip 2-step ISTA unmixing `HierarchicalGodUnfolderV4CUDA`.
2. `training/losses/god_manifold_v4_loss.py`: Pure continuous vector/bucket losses (`GodManifoldV4LossWeights`, `compute_hierarchical_unfold_loss`, `compute_muvera_folded_ip_loss`, `compute_god_v4_manifold_loss`, `evaluate_god_v4_health`), zero char decoder / zero discrete CE, float32 autocast-disabled math.
3. `training/train_phase0_v4_cuda.py`: Standalone Phase 0 v4 trainer with `--sonar_mode online|offline`, isolated `checkpoints/p0_v4`, #064 Drive mount guard, #068/#069 `.npz` repair/validation reuse.
4. `tools/extract_embeddings_sonar_cuda.py` & `dataset_config_v4.json`: Offline 2D chunked extractor for `sonar` `(N, 1024)` + `sonar_muvera` `(N, 2112)` and v4 dataset config.
5. `dev_tests/test_phase0_v4_hierarchical_god.py`: Offline (`HF_HUB_OFFLINE=1`) verification suite.

Referenced kb docs:
- `/Users/kael/.gemini/Projects/HollyShit/kb/full_pipeline_isotropic_god_and_dual_head_encoder_blueprint.md`
- `/Users/kael/.gemini/Projects/HollyShit/kb/phase0_v3_to_phase5_v5_implementation_and_runbook.md`
- `/Users/kael/.gemini/Projects/HollyShit/kb/z_god_role_and_planning_space_drift.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Post-Merge 终验 · #082)
- **质量与功能验证**：
  1. `PYTHONPATH=/Users/kael/workbench/HollyShit /Users/kael/workbench/HollyShit/.venv/bin/python -m py_compile model/god_encoder_v4_cuda.py training/losses/god_manifold_v4_loss.py training/train_phase0_v4_cuda.py tools/extract_embeddings_sonar_cuda.py dev_tests/test_phase0_v4_hierarchical_god.py` -> exit `0`。
  2. `HF_HUB_OFFLINE=1 PYTHONPATH=/Users/kael/workbench/HollyShit /Users/kael/workbench/HollyShit/.venv/bin/python /Users/kael/workbench/HollyShit/dev_tests/test_phase0_v4_hierarchical_god.py` -> exit `0` (`ALL PHASE 0 V4 MUVERA+SONAR HIERARCHICAL GOD TESTS PASSED`)：
     - SimHash 正交性与 2D `.npz` 往返：`H` 误差 `1.19e-07`、`P` 误差 `4.77e-07`，`validate_npz_archive` 通过 `(8, 2112)` float16 往返校验；
     - 施受调换区分：`cos('猫追老鼠','老鼠追猫')=0.8619 < 0.96`，且远高于无关句 `0.1049`，全零/空行无 `NaN`；
     - 40 步 6 师零跳连收敛：`init_loss=25.8108 -> final_loss=1.7714`，`l1_active_cos=0.9986`、`l1_gate_acc=1.0000`、`l2_active_cos=0.9986`、`l2_gate_acc=1.0000`、`recon_cos_mean=0.9983`，球面范数与 BF16 autocast 均正常；
     - 离线抽块 + Online/Offline 双模冒烟 + 断点重载对齐：`max_diff=0.00e+00`。
  3. `training/train_phase0_v4_cuda.py --help` 与 `tools/extract_embeddings_sonar_cuda.py --help` -> exit `0`。
- **非覆盖与交付检查**：
  - `git -C /Users/kael/workbench/HollyShit status --short` 确认 `0` 个已追踪文件被修改/删除，新增文件：`model/god_encoder_v4_cuda.py`、`training/losses/god_manifold_v4_loss.py`、`training/train_phase0_v4_cuda.py`、`tools/extract_embeddings_sonar_cuda.py`、`dataset_config_v4.json`、`dev_tests/test_phase0_v4_hierarchical_god.py`（`dev_tests/` 已在 `.gitignore` 中）；所有 Phase 0 v3 源码完整保留。
