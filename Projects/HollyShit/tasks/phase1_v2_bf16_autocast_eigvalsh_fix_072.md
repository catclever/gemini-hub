---
id: phase1_v2_bf16_autocast_eigvalsh_fix_072
title: Phase 1 v2 BFloat16 Autocast eigvalsh 与流形协方差 FP32 防护修复
status: completed
priority: high
tags:
- phase1-v2
- bf16
- amp
- bugfix
session: 6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a
---

# Phase 1 v2 BFloat16 Autocast eigvalsh 与流形协方差 FP32 防护修复

## 任务目标与背景
Fix `NotImplementedError: "linalg_eigh_cuda" not implemented for 'BFloat16'` at `training/losses/char_encoder_v2_loss.py:439` (`compute_token_subspace_vicreg_loss`) during Phase 1 v2 AMP (`bfloat16`) training on Colab L4. Wrap all downstream covariance/eigvalsh/similarity/orthogonality/probe loss computations in `_fp32_autocast_off` (`torch.autocast(..., enabled=False)`) with explicit `cov.to(dtype=torch.float32)` for `torch.linalg.eigvalsh`, matching Phase 0 v3 `god_manifold_loss.py` and `kb/pytorch_amp_fp16_and_mps_layernorm_gotchas.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证 (Quality & Functional Verification)
- 语法编译检查：`python3 -m py_compile model/phase1_charencoder_cuda.py training/losses/char_encoder_v2_loss.py dev_tests/test_task_070_phase1_v2_colab_ready.py` 退出码 `0`。
- 合并后全套单测：`.venv/bin/python3 -m unittest dev_tests/test_task_070_phase1_v2_colab_ready.py -v` 实测 `Ran 6 tests in 0.980s, OK`（6 项全部通过）：
  - `test_bfloat16_autocast_distill_loss_and_health_safety`：在 `torch.autocast(device_type="cpu", dtype=torch.bfloat16, enabled=True)` 及显式 `bfloat16` 输入下完整执行 `compute_token_subspace_vicreg_loss`、`compute_phase1_v2_distill_loss`、`.backward()` 与 `evaluate_phase1_v2_health`，验证 `nn.Linear` 投影头走 `bfloat16`，而下游协方差矩阵、`torch.linalg.eigvalsh`、Stiefel 正交损失、中心化余弦相似度及词表锚点探针全部严格退出 `autocast` 以 `float32` 运行，零 `NotImplementedError` 且全部参数梯度有限。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- Git Commit SHA：`28b3c81`（`fix(phase1-v2): guard eigvalsh and manifold covariance losses from bf16 autocast (#072)`），包含 `model/phase1_charencoder_cuda.py` 与 `training/losses/char_encoder_v2_loss.py`。
- 远程推送目标：`git push origin main` 已直接推送至 `https://github.com/catclever/HollyShit.git`（`87a942b..28b3c81 main -> main`）。
