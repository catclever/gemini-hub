---
id: probe_route_a_coarse_rank_and_soft_gs_115
title: 'Route A Step A0: Coarse-Rank #098 Lower-Bound & Soft GS Right-Brain Probe'
status: completed
priority: high
tags:
- phase5
- route-a
- a0-probe
- soft-gs
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Route A Step A0: Coarse-Rank #098 Lower-Bound & Soft GS Right-Brain Probe

## 任务目标与背景
Route A Step A0 local Apple Silicon MPS probe (zero Colab CU) before fine-tuning Left Brain (A1) or retargeting Right Brain (A2):
1. Part A0-1 (Zero-Training Frozen #098 Coarse-Rank Sweep & Condition-Swap Probe): fit FP64 SVD basis on 1,600 corpus_planb_50k train turns; sweep Principal-k in {32, 64, 128, 256, 1024} (+ ridge-tail check at k=64/128) on 200 unseen Val beats decoded by frozen #098 Left Brain with real running ctx_tokens; report EVR, raw/wht cos, CharAcc, BigramF1, RT_cos, Val_Sem_R1, NonStut, UTF8%, 64-beat Condition-Swap sensitivity (Target vs Orig RT_cos & WinRate), and 10 side-by-side Chinese decoded samples.
2. Part A0-2 (Coarse-Intent Right-Brain Predictability & Soft Gram-Schmidt Ablation): train 3 compact arms (300 steps, bs=32) on same 1,600/240 split (rb_coarse_no_gs, rb_coarse_soft_gs k=128, rb_coarse_soft_gs k=64) replacing #114 hard 100% u_macro deflation with bounded learnable soft deflation u - alpha*Proj_Q(u) (alpha in [0, 0.35], preserving shared topic axis while still feeding u_rem/rho as input features); report Subspace_Cos@k (k=32/64/128), CopyPrev/Period2/CrossSentRepeat traps, CrossSentMacroCos vs GT, SameDocProgAUC, and 8-prompt frozen #098 closed-loop sanity check.

Relevant KB docs:
- kb/phase4_v43_simplex_1p6m_graduation_098.md
- kb/phase5_v62_progression_collapse_114.md
- kb/graveyard/grave_hard_gs_deflation_and_rightside_rvq_collapse_114.md
- kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

1. **质量与功能验证**
   - 单测（复用 dev 实测，合并后不重跑）：`/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest tests/test_route_a_a0_probe_task_115.py -v` -> `5/5 PASS (OK in 51.598s)`；merger 转正后 `py_compile` 4 文件 exit 0，`grep _task_115` 0 残留。
   - 全量 MPS 实跑：`python -u -m experiments.phase5_v6_reasoning.route_a_probe.probe_runner_task_115 --device mps --n_train 1600 --n_val 240 --a01_decode_n 200 --swap_n 64 --a02_steps 300 --batch_size 32` exit 0，耗时 `16m18s` (`976.61s`)，零 Colab CU。
   - Part A0-1（冻结 `#098` 零微调，200 未见验证拍）：`k=128` 达 `wht_cos=0.8639, RT_cos=0.8728, ValSemR@1=94.5%, SwapWin=100%`；`k=64` 达 `wht_cos=0.7426, RT_cos=0.7721, ValSemR@1=85.0%, SwapWin=100%`；`k=32` 语义丢失（`56.5%`）；非线性岭回归尾部收益可忽略。
   - Part A0-2（300 步粗意图右脑 + 软 GS）：软 GS（`alpha=0.187`）消除 `#114` 脱流形崩盘（`LiftWht=0.2382/0.2428` vs `#114` 硬 GS `0.0942`，零 `e|e` 崩溃），`CopyPrev 22.4%->1.2–1.5%`，`P2Osc 39.1%->8.8%`，`XSentRep 65.0%->20.4%`，`ProgAUC 0.505->0.556`。补充口径核验：原生多句验证对（`n=101`）真实跨句余弦 `raw_cos=0.5010 / wht_cos=0.3223`，拼接两文档对（`n=143`）仅 `wht_cos=0.0483`（已更正 `#114` KB/graveyard）。
2. **交付与环境流向**
   - 代码已转正落地（本地未提交）：`experiments/phase5_v6_reasoning/route_a_probe/{__init__,probe_modules,probe_runner}.py`、`tests/test_route_a_a0_probe.py`；报告在 `experiments/phase5_v6_reasoning/results/route_a_a0_probe_115/`。
   - 知识库已沉淀：active `kb/route_a_a0_coarse_rank_and_soft_gs_probe_115.md`，并同步修正 `kb/phase5_v62_progression_collapse_114.md` 与 `kb/graveyard/grave_hard_gs_deflation_and_rightside_rvq_collapse_114.md`。
