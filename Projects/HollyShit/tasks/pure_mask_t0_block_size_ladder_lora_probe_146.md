---
id: pure_mask_t0_block_size_ladder_lora_probe_146
title: 0-CU 纯 t=0 零泄漏掩码波前阶梯验毒：4字 (T0) vs 2字 (T1) vs 1字 (T2) 可插拔 LoRA 实测
status: completed
priority: high
tags:
- phase4
- phase5
- pure-mask-simplex
- block-ladder
- zero-cu
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 0-CU 纯 t=0 零泄漏掩码波前阶梯验毒：4字 (T0) vs 2字 (T1) vs 1字 (T2) 可插拔 LoRA 实测

## 任务目标与背景
0-CU local MPS 3-arm controlled Pure-t=0 Masked Simplex LoRA ladder over frozen #098 (base_weights_max_abs_diff==0.0, pluggable LoRA r=16 2.21M adapters per #120) trained on the cached 17,642 real Arm 1 Chinese micro-beat pairs (zh_arm1_lora_pair_cache.pt). Fixes #142's t_row*gamma (gamma=8.0) ground-truth leak (>65% batches leaked argmax(z_t)==tgt_ids before Layer 1) by training strictly at t_unlocked=0.0 (zero target leakage) and eliminates 6-step ODE overhead via 1 single forward pass per wave, with 25% prefix-token dropout to preserve >=90% CondSwap_WinRate (blocking #092 posterior collapse). Compares block_size ladder: T0 (block_size=4 chars/wave, ~3 passes/beat) vs T1 (block_size=2 chars/wave, ~6 passes/beat) vs T2 (block_size=1 char/wave, ~10-12 passes/beat, 2x fewer passes than #098's 24 ODE passes while keeping Mamba/GatedDeltaNet Right Brain 100% 1-beat-per-sentence). Evaluates compound tearing elimination, CondSwap_WinRate (>=90%), ZH CL RT, SemR@1, EntRec, BigramF1, NonStut, and TrainBank_VCR (<5%). Referenced KB: kb/graveyard/grave_semi_parallel_3x4_wave_and_anchor_glue_intra_block_collision_142.md, kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md, kb/graveyard/grave_unconditioned_single_weight_and_36letter_nat_collision_120.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track)

### 1. 质量与功能验证 (Quality & Functional Verification)
- **单元测试（复用 `dev` 沙盒单次实测证据）**：`pytest -q tests/test_pure_mask_block_ladder_probe.py` — **`6 passed in 2.497s`**（含 forward pre-hook 数学证明 `T0/T1/T2` 全程 `z_t[~locked_bool].abs().max() == 0.0` 零 `t_row * gamma` 泄漏、MPS `float64` 双向转换 AST 回归锁、冻结 `#098` `base_weights_max_abs_diff == 0.0`）。
- **0-CU Apple Silicon MPS 实测跑通（`3079.5s` / `51m23s`，exit code `0`）**：
  - `S0_Frozen098` (`24.00` fwd/beat): `Val_CE_t0=7.808`, `ZH_BgHit=69.5%/69.8%`, `CondSwap=100.0%`, `ZH_Val_CL_RT=0.751`, `SemR@1=81.2%`, `NonStut=99.7%`。
  - `T0_PureMask_B4` (`4字/波`, `2.80` fwd/beat): `Val_CE_t0=5.246`, `ZH_BgHit=60.1%/60.3%`, `CondSwap=100.0%`, `ZH_Val_CL_RT=0.718`, `SemR@1=68.8%`, `NonStut=93.0%`。
  - `T1_PureMask_B2` (`2字/波`, `4.99` fwd/beat): `Val_CE_t0=4.888`, `ZH_BgHit=63.5%/64.8%`, `CondSwap=99.2%`, `ZH_Val_CL_RT=0.717`, `SemR@1=87.5%`, `NonStut=97.4%`。
  - **`T2_PureMask_B1` (`1字/波`, `9.44` fwd/beat, `2.5×` faster)**: `Val_CE_t0=4.295`, **`ZH_BgHit=80.0%/80.9%`**（追平自然中文 GT 上限 `79.5%/79.0%`）, **`CondSwap=98.4%`**（零 `#092` 坍缩）, **`SemR@1=87.5%`**, **`NonStut=99.9%`**, `TrainBank_VCR=2.1%`, `CL_Trap=70.4%`, `ZH_Val_CL_RT=0.717`。
  - **诚实定性结论**：`T2` 彻底跑赢 `T0/T1/S0` 消除了局部拆字/词汤（`姓表主址` 消失），但受限于 `2.2M` LoRA + `17,642` beats 极小中文语料（`Val_CE_t0=4.295` 对应字困惑度 `~73`）与冻结 `v6.3` 内容噪声（`cos_to_GT=0.51`），完整从句仍偏“半通顺伪中文”，需后续在 Colab 上对 `T2` 做左脑全量中文语料扩容。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **产物路径**：
  - `model/pure_mask_block_ladder_lora_v1.py`
  - `experiments/phase5_v6_reasoning/pure_mask_block_ladder_probe.py`
  - `tests/test_pure_mask_block_ladder_probe.py`
  - `experiments/phase5_v6_reasoning/results/pure_mask_ladder_146/pure_mask_ladder_report.{md,json}`
- **KB 沉淀**：已录入 `kb/pure_mask_t0_block_size_ladder_146.md`（含 3 条 pitfalls 同步）。
- **Git / Colab 状态**：5 个 `#146` 文件已合并在本地工作树待公主验收后提交推送；Colab 全程 `0.00 CU`（`0.00/hr`）。

## 审计勘误（#146 → #147 前置排查）
1. **归因修正**：`Val_CE_t0 = 4.295` 混杂了右脑 Arm 1 预测噪声（`cos_to_GT = 0.51`）与左脑容量，不能在无 Oracle GT `z_god` 对照前归因给左脑容量。
2. **成词率修正**：`80.9%` 使用训练集自身 bigram 表且叠加低温采样（`temp=0.55, top_k=12`）与短语级打转（`DistBigram=0.852`），撤回“追平真人”绝对结论，仅保留 `b=1 > b=2 > b=4` 相对结论。
3. **抗坍缩与耗时修正**：`CondSwap = 98.4%`（`margin = 0.323`）仅在 `<=20` 字短拍 + 弱 `2.2M` LoRA 下成立，扩容需补按字位 `ΔCE(pos)` 与 `L<=40` 压测；墙钟实际加速为单拍 `1.2×` / 闭环 `2.0×`，且拍长 `>24` 字后前向次数反超 `#098`；`SemR@1 +6.3pp` 为 `1/16` 噪声。

- **Git 归档与推送**：已提交至 `main`（Commit `5bbc755`，5 个干净文件，未触碰 `code_anchor/` 与 `checkpoints/`）并推送到 `origin/main`；已静默回收旧 `dev` 子代理 `0bc283e8`。
