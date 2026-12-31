---
id: callosum_parametric_manifold_denoiser_probe_139
title: 路线 1 Step 1A (0-CU 门禁)：参数化胼胝体流形去噪器 (纯测地 CFM vs 乘积子空间投影) 替代 1-NN 查表验证
status: completed
priority: high
tags:
- phase5
- corpus-callosum
- manifold-denoiser
- route1-step1a
- zero-cu
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 路线 1 Step 1A (0-CU 门禁)：参数化胼胝体流形去噪器 (纯测地 CFM vs 乘积子空间投影) 替代 1-NN 查表验证

## 任务目标与背景
Route 1 Step 1A (0-CU local MPS gate before Step 1B ~3-5 CU Colab joint fine-tune): Replace #136's non-generative 59k 1-NN sentence lookup table with a parametric, differentiable Callosum Manifold Denoiser/Projector (ZERO sentence bank at inference, pure Chinese full 1024-D with coarse_proj_k=None). Compare 3 arms over cached #135 Arm 1 (callosum_full_u_indep4): R0 NoRefiner baseline vs R1 GeodesicCFM_Refiner (conditional geodesic flow matching on S^1023 from full 1024-D isotropic Gaussian sphere noise conditioned on noisy Principal-128 + 15% CFG dropout, strictly instantaneous velocity matching with ZERO endpoint centroid-regression loss) vs R2 ProductSubspace_Projector (full 1024x1024 QR-completed PCA orthogonal basis split into G=16 x 64-D subspaces x C=256 learned sub-prototypes = 256^16 novel combinations, #040-compliant unit-normalized soft combination before Straight-Through sharpening + usage entropy regularization). Self-supervised training on 59,659 Train micro / 8,952 Train macro vectors under synthetic 2-sentence convex mixture + angular noise corruption (zero Val leakage). Gates: (1) Chinese CL RT >= 0.880 & NonStut >= 95%; (2) Generativity/non-copy: Train-bank nn_cos_1024 > 0.98 rate < 5%; (3) End-to-end finite non-zero gradient flow du_refined/du_rough for Step 1B Colab unfreezing. Referenced KB: kb/callosum_manifold_snap_and_oracle_ceiling_136.md, kb/graveyard/grave_corpus_callosum_v0_frozen_p1v3_135.md, kb/graveyard/lookback_pos_emb_shortcut_and_st_jacobian_trap.md, kb/phase5_v62_progression_collapse_114.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（2026-12-31，0.00 CU 本地 MPS 门禁拦截生效 — NO-GO 进原版 Step 1B）
- **质量与功能验证（单测单次执行复用 dev 证据）**:
  - 命令：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_callosum_parametric_denoiser_task_137.py -v`（合并后对应 `tests/test_callosum_parametric_denoiser.py`）
  - 结果：**`7/7 PASS (OK)` in `2.509s`**（含双向 MPS `float64` 隔离 AST 审查、断点复用 `--reuse_refiner_ckpts` 及端到端梯度流验证）。
- **全量 MPS 3 臂实测证据（`task-5696`，`543.4s` / `9m06s`，exit code `0`）**:
  - `R0_NoRefiner_ZH1024`（基线）：`ZH Val CL RT = 0.759`, `SemR@1 = 87.5%`, `VCR = 0.0%`（词汤）。
  - `R1_GeodesicCFM`：`ZH Val CL RT = 0.741 (-0.018)`, `Val wht = 0.595`, `nn_cos_1024 = 0.664` — **Gate 1 FAIL**（盲连续 `R^1024` MLP 缺乏离散词表语法约束且存在 `u_noisy` 条件泄漏，无法凭空合成单一表层措辞的 `896-D` 字形指纹，`#098` 并行 NAT 依旧发生多措辞相位撞车）。
  - `R2_ProductSubspace (16x64D x 256)`：`ZH Val CL RT = 0.517 (-0.242)`, `Val wht = 0.177`, `CodePPL = 190.3` — **Gate 1 FAIL**（`P1 v3` 全维全息耦合不可按独立线性子块拼装 + `64-D` 单级 256 码覆盖失真）。
- **止损与架构结论**:
  - `0.00 CU` 门禁成功拦住无效 Colab 烧卡（`0/2` Ready for Step 1B）；已写入知识库墓地 `kb/graveyard/grave_parametric_r1024_manifold_denoiser_and_product_vq_139.md`。等待用户审阅复盘。

## 交付闭环（2026-12-31）
- **Commit**: `223ff16` `feat(phase5-callosum): add parametric manifold denoiser falsification probe (GeodesicCFM / ProductSubspace) (#139)` — 5 files, +5053（`model/callosum_manifold_refiner_v1.py`、`experiments/phase5_v6_reasoning/callosum_parametric_denoiser_probe.py`、`tests/test_callosum_parametric_denoiser.py`、`results/callosum_parametric_denoiser_139/parametric_denoiser_report.{md,json}`）。
- **Push**: `origin/main` `33ea701..223ff16`。`checkpoints/callosum_denoiser_139/` 保持 gitignore；工作区无关未跟踪项 `code_anchor/`、`tests/test_code_anchor_step0.py` 未动。
- **结论**：0-CU 门禁拦截成功，原版 Step 1B（盲连续去噪器 + Colab 联合解冻）取消。
