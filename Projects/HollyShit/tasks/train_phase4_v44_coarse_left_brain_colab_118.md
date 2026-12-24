---
id: train_phase4_v44_coarse_left_brain_colab_118
title: 'Route A Stage A1-Train: Phase 4 v4.4 Coarse-Conditional Left Brain Trainer
  & Colab L4 Run'
status: completed
priority: high
tags:
- phase4-v44
- route-a
- a1-train
- colab-l4
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Route A Stage A1-Train: Phase 4 v4.4 Coarse-Conditional Left Brain Trainer & Colab L4 Run

## 任务目标与背景
Route A Stage A1-Train (Phase 4 v4.4 Coarse-Conditional Left Brain, depends on #117): build `training/train_phase4_v44_coarse_left_brain_cuda.py` and CPU unit tests (`tests/test_phase4_v44_coarse_trainer.py`), then run Stage A1-Prep + Stage A1-Train on Colab L4 (`catclever` via PVE-resident driver, pure Python Drive REST v3, zero rclone on GPU VM).
Specs:
- Zero architecture change: warm-start exact `#098` `SimplexFlowBrocaV43(n_layers=8, d_flow=512, n_heads=8, stabilize_bf16=True)` + `AnchorV4ChunkLengthPredictor` from `phase4_v43_simplex_1p6m.safetensors`.
- Batch mix (20,000 steps, eff_bs=256, lr 8e-5 -> 1e-5 cosine, warmup=1000): 30% clean nested-rank `{64:0.30, 128:0.35, 256:0.15, 1024:0.20}` + 40% calibrated prompt-mean structured degradation (`Cos@k in [0.45, 0.88]`, `macro_dropout=0.35`) + 30% real filtered `step-12500` GTA shards (`k=128 60% / k=64 25% / k=1024 15%`).
- Pass `z_chunk_clean_wht=None` so `AnchorV4ChunkLengthPredictor` trains on coarse/degraded/GTA vectors too.
- 4-Gate Scorecard at Step 0 / 5k / 10k / 15k / 20k: (1) `#098` k=1024 retention + clean k=128/64 lift; (2) Val-GTA `v6_tf_fused_k128/k64` fluency/fidelity lift + 8 hybrid-routed (`pi>=0.5 -> k=1024`, else `k=128`) closed-loop Showcase prompts; (3) Degraded `SwapWin >= 85%`, `CondSwapWin >= 95%`, `zero_mean_baseline ValSemR@1 <= 10%`; (4) `NonStut >= 99%`, `UTF8 = 100%`. Export unified `phase4_v44_coarse_left_brain.safetensors` bundling `pca.mu_sub / pca.V_all`.
Handoff origin: planned in conversation://65b02f14-c057-4f1a-b740-e0ebab41e207 after #116 A0.5 calibration.

Relevant KB docs:
- kb/route_a_a05_v6_coarse_calibration_116.md
- kb/phase4_v43_simplex_1p6m_graduation_098.md
- kb/left_brain_non_autoregressive_design_constraint_097.md
- kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 进行中交付追踪（2026-12-23）
- **本地代码与单测（已完成并推库）**：
  - GitHub `origin/main` Commit `53e6460`（含 `#114`–`#118` 全部脚本、单测与本地评测报告；`training/phase4_v44_eval_suite.py`、`training/train_phase4_v44_coarse_left_brain_cuda.py`、`tests/test_phase4_v44_coarse_trainer.py`）。
  - 单测（dev 实测，合并后仅做 `py_compile` exit 0 与 0 残留校验）：`/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest tests/test_phase4_v44_coarse_trainer_task_118.py -v` -> `4/4 PASS in 30.560s`（CPU `--smoke` 含 GTA 缓存 + Step 0 基线 + 2 步训练 + 断点续训至 step 3 + `.safetensors` 含 `pca.*` 导出）。
- **Colab GPU 抢机与执行（PVE 后台常驻运行中）**：
  - PVE 路径：`/root/colab_staging/_tasks/holly_p4_v44_a1_v1/{driver_p4_v44_a1.sh, vm_run_p4_v44_a1.py}`，`PID=1978727`（`PPID=1` 常驻，`MAX_CYCLES=240`，`180s` 轮询）。
  - 策略：单赢家 `A100 -> L4` 依次回退（每轮先抢 A100，`503` 且确认 `0` 活跃会话后再试 L4；VM 内按显存自适应 `128×2` / `64×4`，统一 `eff_bs=256`，纯 Python Drive REST v3 零 `rclone`）。
  - Cycle 1 实测两边 `503`（`catclever` 余额 `3373.28 CU`，`0.00/hr`，`0` 活跃会话），已进入无人值守自动轮询。

## Stage A1 终版完成与实测证据（2026-12-24）
1. **质量与功能验证**
   - Stage A1-Prep：`65,000` 轮（`661` 条 Val-1000 去重），`9` 个 FP16 分片，保留 `203,691 / 247,497` 拍（`82.3%` 通过 `Cos@128 >= 0.45`）。
   - Stage A1-Train `eval_step_020000`（`Val-1000`）：
     - `clean_k64`: `RT=0.7760 (+0.0492), SemR@1=0.8672, BigramF1=0.3081 (+0.1205)`
     - `clean_k128`: `RT=0.8617 (+0.0073), SemR@1=0.9531, BigramF1=0.4531 (+0.0844)`
     - `v6_tf_fused_k128`: `RT=0.6871 (+0.0255), SemR@1=0.5625, BigramF1=0.2275 (+0.0666)`
     - `v6_tf_fused_k64`: `RT=0.6178 (+0.0100), SemR@1=0.4531, BigramF1=0.1565 (+0.0527)`
     - Gate 3 PASS：`SwapWin=95.3%, CondSwap=100.0%, zero_mean SemR@1=0.0156`
     - `k1024_retention`: `RT=0.9628, SemR@1=0.9830, CharAcc=0.4435 (-0.2884), EntRec=0.6150 (-0.1200), NonStut=0.9878`
   - 本地 MPS 80 条 `k=1024` 并排真句对照（`compare_098_vs_v44_k1024.py`）：定位退化根因为漏字/漏数字/漏空格（如 `GCD (108, 36)->(108, 6)`、`2008->08`、`outputs->outpts`），非无害同义改写。
2. **交付与环境流向**
   - 算力账单：`catclever` 余额 `3353.04 CU`（总计花费 `20.24 CU`），已停机归零（`0.00/hr`、`0` 活跃会话）。
   - Drive & 本地权重已就位：`checkpoints/p4_v44_coarse_left_brain/phase4_v44_coarse_left_brain.safetensors`（`295,152,124` B）+ 全部里程碑报告；KB 已记录 `kb/phase4_v44_coarse_left_brain_a1_118.md`。
