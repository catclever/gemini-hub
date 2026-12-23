---
id: probe_route_a_a05_v6_real_coarse_calibration_116
title: 'Route A Step A0.5: Real v6 Step-7k Coarse-Intent Calibration & Frozen #098
  Decode Probe'
status: completed
priority: high
tags:
- phase5
- route-a
- a05-v6-calibration
- gta
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Route A Step A0.5: Real v6 Step-7k Coarse-Intent Calibration & Frozen #098 Decode Probe

## 任务目标与背景
Route A Step A0.5 local Apple Silicon MPS calibration probe (zero Colab CU) on the REAL trained Phase 5 v6 Right Brain (local step-7000 checkpoint `resume_phase5_v6_reasoning.pt`) + frozen P1 v3 + frozen #098 Left Brain:
1. Fit PrincipalSubspaceProjector on 1,600 train turns (same canonical split & whitener as #115) and evaluate strictly on unseen Val turns, separating native multi-sentence turns vs single-sentence/all val turns (NO chained 2-doc pollution!).
2. Run REAL v6 step-7000 Right Brain in TWO modes (both `force_zero_think=True` answer phase):
   - Mode A (Strict Teacher-Forced GTA mode): feed GT prompt beats, GT sentence macro `u_macro_gt`, and GT `u_prev_beat`, extract v6's predicted next-beat vectors (`mu_prior`, `flow_sample`, AND pointer-fused `u_pred_fused`). Measure full-1024 `wht_cos`/`raw_cos` AND nested subspace `Cos@32`, `Cos@64`, `Cos@128`, `Cos@256` (mean, median, p10/p25/p75/p90 quantiles!), PLUS structured-error diagnostics: projection ratio onto prompt/turn mean (regression-to-mean shrinkage factor!), radial norm shrinkage in `c_k`, and `NN_Cos@k` to train bank.
   - Mode B (Real Autoregressive Closed-Loop Rollout on Val & 8 Showcase Prompts): compare frozen `#098` decoding of (i) v6 raw `full_1024`, (ii) v6 projected-lifted `k=128`, (iii) v6 projected-lifted `k=64` — BOTH for Teacher-Forced GTA beats (on 128 unseen Val beats with real running prefix `ctx_texts`: `RT_cos`, `ValSemR@1`, `BigramF1`, `NonStut`, plus **Degraded Condition-Swap WinRate** & **Mean-Condition Ablation**!) AND for Autoregressive Closed-Loop Rollout (8 Showcase prompts + 24 unseen Val turns).
3. Goal: empirically calibrate A1's exact degradation/GTA distribution and decide whether v6 (projected to k) can directly serve as A1's coarse GTA teacher without retraining.

Relevant KB docs:
- kb/route_a_a0_coarse_rank_and_soft_gs_probe_115.md
- kb/phase4_v43_simplex_1p6m_graduation_098.md
- kb/phase5_v62_progression_collapse_114.md
- kb/graveyard/grave_hard_gs_deflation_and_rightside_rvq_collapse_114.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

1. **质量与功能验证**
   - 单测（复用 dev 实测，合并后不重跑）：`/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest tests/test_route_a_a05_v6_calibration_task_116.py -v` -> `4/4 PASS (0 failed in 35.091s)`；merger 转正后 `py_compile` 3 文件 exit 0，`grep _task_116` 0 残留。
   - 全量 MPS 实跑：`python -u -m experiments.phase5_v6_reasoning.route_a_probe.v6_calibration_runner_task_116 --device mps --n_train 1600 --n_val 240 --a05_decode_n 128 --swap_n 64 --flow_steps 8 --num_candidates 4 --batch_size 16` exit 0，耗时 `4m16s` (`254.97s`)，零 Colab CU。
   - Part A0.5-1（240 条零拼接验证集 = 97 原生多句 + 143 单句，814 拍；`v6` step-7000 `whitener` 误差 `0.00e+00`）：GT 宏观 TF `v6_tf_fused` 达 `FullWht=0.650, Cos@64=0.728 (med 0.755), Cos@128=0.697 (med 0.720, p10=0.441)`；自预测宏观 `v6_pred_macro_fused` 为 `FullWht=0.374, Cos@128=0.383`（宏观 `wht_cos=0.488`）。真实误差几何为 `NormR=1.07–1.18` + 向 Prompt 均值拉偏（`PMeanCos@128` `0.312->0.406/0.495`）。
   - Part A0.5-2（冻结 `#098` 解码，128 拍 / 64 互换）：`v6_tf_fused_k128` 达 `RT=0.6762, ValSemR@1=56.3%, SwapWin=96.9%, CondSwapWin=100%`（超过 `full1024` 的 `54.7%`）；`zero_mean_baseline` 掉至 `ValSemR@1=0.78%, SwapWin=43.8%`；Part A0.5-3 确认自由生成拍走 `k=128` 更干净，高 `pi` 实体抄写拍需保留 `k=1024`。
2. **交付与环境流向**
   - 代码已转正落地（本地未提交）：`experiments/phase5_v6_reasoning/route_a_probe/{v6_calibration_helpers,v6_calibration_runner}.py`、`tests/test_route_a_a05_v6_calibration.py`；报告在 `experiments/phase5_v6_reasoning/results/route_a_a05_v6_calibration_116/`。
   - 知识库已沉淀：active `kb/route_a_a05_v6_coarse_calibration_116.md`。
