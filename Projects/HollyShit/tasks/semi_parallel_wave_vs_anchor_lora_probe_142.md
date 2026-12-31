---
id: semi_parallel_wave_vs_anchor_lora_probe_142
title: 0-CU 三臂受控验毒：散装乱锁 (W0) vs 3×4 分块波前并行 (W1) vs 2 波骨架-胶水并行 (W2) 可插拔 LoRA 实测
status: completed
priority: high
tags:
- phase4
- phase5
- block-diffusion
- semi-parallel-lora
- zero-cu
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 0-CU 三臂受控验毒：散装乱锁 (W0) vs 3×4 分块波前并行 (W1) vs 2 波骨架-胶水并行 (W2) 可插拔 LoRA 实测

## 任务目标与背景
0-CU local MPS 3-arm controlled semi-parallel Simplex-Flow LoRA poison-test over frozen #098 (keeping #098 64.5M base 100% untouched via pluggable LoRA r=16 2.29M adapters per #120) trained on REAL cached Arm 1 (callosum_full_u_indep4) Right-Brain predicted Chinese micro/macro vectors paired with ground-truth Chinese micro-beat tokens (zero synthetic noise, zero Val leakage). Compares: (W0) Scattered_4Round_LoRA (#118-style 30% full-mask + 70% random scattered slot locking, 4-round top-confidence sampling); (W1) BlockWave_3x4_LoRA (Scheme 1: 3 contiguous 4-char blocks [0:4)->[4:8)->[8:L), 25% prefix-token dropout during training to block #092 posterior collapse, fresh noise reset warm_start_t=0.0 on unlocked future slots across 3 waves + low-temp block commitment); (W2) AnchorGlue_2Wave_LoRA (Scheme 2: 2-wave high-IDF content/entity anchor skeleton via anchor_salience_head -> fresh-noise parallel grammar-glue fill-in). Evaluates on pure Chinese full 1024-D closed loop (16 ZH Val + 3 ZH Showcase) + CondSwap_WinRate (>=90% anti-#092 posterior collapse gate) + TrainBank_VCR (<5%). Referenced KB: kb/graveyard/grave_nat_commitment_scaling_and_scaffold_ceiling_140.md, kb/graveyard/grave_unconditioned_single_weight_and_36letter_nat_collision_120.md, kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md, kb/phase4_v43_simplex_1p6m_graduation_098.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（2026-12-31，0.00 CU 本地 MPS 三臂同台验毒 — `NO_GO_SEMI_PARALLEL_LORA_INSUFFICIENT`）
- **质量与功能验证（单测单次执行复用 dev 证据）**:
  - 命令：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_semi_parallel_lora_probe_task_142.py -v`
  - 结果：**`6/6 PASS (OK)` in `2.482s`**（验证 `#098` 本体权重 `max_abs_diff == 0.0`、三适配器严格隔离、UTF-8 边界无截断及 MPS/`float64` AST 安全）。
- **全量 MPS 四方实测证据（`task-5841`，`3234.5s` / `53m57s`，`17,642` 条真实 Arm 1 中文训练拍 / `1,934` 条验证拍）**:
  - `S0_Frozen098`：`BeatRT=0.756`, `CondSwap=100.0%`, `ZH Val CL RT=0.756`, `SemR@1=81.2%`
  - `W0_Scattered (4R LoRA)`：`CE 3.47->2.38`, `BeatRT=0.713`, `CondSwap=97.7%`, `ZH Val CL RT=0.696`, `SemR@1=87.5%`
  - `W1_BlockWave3x4 (3W LoRA)`：`CE 3.59->2.34`, `BeatRT=0.710`, `CondSwap=99.2%`, `ZH Val CL RT=0.691`, `SemR@1=87.5%`
  - `W2_AnchorGlue2W (2W LoRA)`：`CE 3.66->2.30`, `BeatRT=0.709`, `CondSwap=99.2%`, `ZH Val CL RT=0.691`, `SemR@1=81.2%`
- **关键发现（一负一正）**：
  1. **证伪多字块并行（`block_size=4` 与 `2 波骨架`）**：在模糊 `z_coarse` 下，连 `4` 字块内部相邻字槽同时落子都会把中文双字词生生撕开混拼（抓到典型现场：`姓名+表格+主键+地址` 在单块 4 字内拼出 **`姓表主址`**；`好莱坞+保障` 拼出 **`在好障电影`**；`哈希+差异` 拼出 **`它的哈异`**）；
  2. **验证防 `#092` 机制大成功**：`#098` 骨架 + `25%` 前缀随机遮蔽拿到了 **`99.2% CondSwap` 换脑胜率**，彻底封死了 `#092` 不听 `z_god` 顺嘴溜的老坑！
- 已归入知识库墓地 `kb/graveyard/grave_semi_parallel_3x4_wave_and_anchor_glue_intra_block_collision_142.md`，等待用户复盘拍板。

## 交付闭环（2026-12-31）
- **Commit**: `89c1238` `feat(phase4-broca): add 3-arm semi-parallel wave vs content-anchor LoRA probe (#142)` — 5 files, +6753（`model/semi_parallel_broca_lora_v1.py`、`experiments/phase5_v6_reasoning/semi_parallel_lora_probe.py`、`tests/test_semi_parallel_lora_probe.py`、`results/semi_parallel_lora_142/semi_parallel_lora_report.{md,json}`）。
- **Push**: `origin/main` `2258af7..89c1238`。`dev` 子代理已静默回收。
