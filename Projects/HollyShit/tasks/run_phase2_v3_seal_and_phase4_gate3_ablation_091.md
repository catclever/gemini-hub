---
id: run_phase2_v3_seal_and_phase4_gate3_ablation_091
title: 执行 Phase 2 v3 32-D 声带封存与 Gate 3 Phase 4 全息左脑 50k 三臂消融（Colab L4）
status: completed
priority: high
tags:
- colab-l4
- phase2-v3
- phase4-v3
- gate3
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# 执行 Phase 2 v3 32-D 声带封存与 Gate 3 Phase 4 全息左脑 50k 三臂消融（Colab L4）

## 任务目标与背景
基于正式毕业的 `charencoder_pt_v3_best` (`step=50,745`, 9/9 PASS) 与冻结 `p0_v4_muvera_sonar_step_48000`，在 Colab L4 (`catclever`, PVE 无人值守托管) 串行执行：
1. **Step 3 · Phase 2 v3 纯 32-D 声带封存**（`training/train_phase2_v3_translator_cuda.py`：`--max_samples 250000 --max_steps 6000 --batch_size 256 --max_seq_len 128 --eval_steps 500 --save_steps 1000`），同步 `translator_32d_best` 回 Drive `hollyshit/checkpoints/p2_v3/` 并回本机验通 Apple Silicon MLX 端物理渲染；
2. **Step 4 · Gate 3 Phase 4 v3 全息左脑 50k 三臂破局消融**（`evals/verify_phase4_v3_holographic_50k.py`：`--corpus_path corpus_planb_50k.jsonl --cond_mode all --steps 10000 --batch_size 128 --save_ckpt`），同步报告与权重回 Drive `hollyshit/evals/p4_v3_50k/` 并自动停机止费。

### 严格遵循参数基准
- `notebooks/HollyShit_Phase2_v3_and_Phase4_Gate3.ipynb`（Commit `ed2eb58`）
- `kb/phase1_v3_step50745_graduation_verification_086.md`
- `kb/plan_b_2plus1_wave_flow_50k_verification_075.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track Verification)

### Track 1 — 质量与数值实证
- **Colab A100 执行（`holly_p2_p4_v3`, NVIDIA A100-SXM4-40GB, `seed=42`, `HEAD=ed2eb58`）**：
  - **Step 3 — Phase 2 v3 纯 32 维声带翻译器（已封板）**：
    - `best_step=4000`（6,000 steps 跑满，`doc_disjoint=True`，Val=2,000，211,644 有效 token + 44,356 PAD）：
      - `sigma=0.00 / 0.05 / 0.10`: `TokAcc = 99.999%`（Short<=32: `100.00%`, Long>32: `99.999%`，仅错 2 字），`Valid/PAD = 100.00%`
      - `sigma=0.20`: `TokAcc = 99.9986%`（仅错 3 字），`Valid/PAD = 100.00%`
    - 跨领域零样本（`corpus_planb_50k.jsonl` Val 1,000 条）：`TokAcc = 99.89%`（`sigma=0.00..0.10`）/ `99.88%`（`sigma=0.20`），`Valid/PAD = 100.00%`。
    - **Mac Apple Silicon 本地 MLX 实权等价验证**（真实 `charencoder_pt_v3_best` `h_sub` + 真实 `translator_32d.safetensors`）：
      - 命令：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python` 对比 `ContinuousToTextTranslator32DCUDA` vs `ContinuousToTextTranslator32DMLX.from_checkpoint(...)`
      - 实测：`vocab_max_diff = 9.537e-6 (< 1e-4)`、`valid_max_diff = 4.292e-6`、`id_match = 100.00%`、`mask_match = 100.00%`、`exact_text = 5/5`（`REAL_WEIGHT_MLX_PARITY: PASS`）。
  - **Step 4 — Gate 3 Phase 4 v3 左脑 50k 三臂消融（`wave_2plus1`, 1,000 Unseen Val，总耗时 `3413.3s`）**：
    - `#075 Ref (P1 v2 flat)`: `CharAcc 26.78% / 33.31% Ora`, `Short 34.75%`, `Long 8.72%`, `BigramF1 35.89%`, `Cavity a=0.85 28.60%`
    - `holo_unfold`: `CharAcc 31.69% / 37.01% Ora`, `Short 40.67%`, `Long 11.33%`, `BigramF1 39.36%`, `UnigramF1 65.09%`, `OrderRet 0.605`, `RT z_god 0.806`, `RoleSwap 0.0%`, `Cavity a=0.85 24.38%`
    - `flat_zgod`: `CharAcc 32.30% / 37.34% Ora`, `Short 41.29%`, `Long 11.89%`, `BigramF1 40.13%`, `UnigramF1 65.85%`, `OrderRet 0.609`, `RT z_god 0.811`, `RoleSwap 0.0%`, `Cavity a=0.85 26.18%`
    - `oracle_h_tokens` (`P_perp(h)` 992-D 严格去 32-D 字符子空间): `CharAcc 57.44% / 74.61% Ora`, `Short 67.71% (Ora 86.32%)`, `Long 34.16% (Ora 48.05%)`, `BigramF1 84.40%`, `UnigramF1 92.62%`, `OrderRet 0.911`, `RT z_god 0.962`, `RoleSwap 20.0%`, `Cavity a=0.85 77.76%`
  - **Gate 3 科学定论**：Phase 2 v3 声带 = **GO（正式封板）**；Naive `z_god -> frozen P0 v4 Unfolder -> Left Brain` 直接扩 1.6M = **NO-GO**（`holo_unfold` 弱于 `flat_zgod` `-0.61 pp CharAcc / -0.77 pp BigramF1 / -1.80 pp Cavity a=0.85`；而 `oracle_h_tokens` 证明左脑流匹配 + 32 维声带本身可达 `84.4% BigramF1 / 0.911 OrderRet`，真正瓶颈是单 1024-D `z_god` 条件带宽）。

### Track 2 — 交付与算力闭环轨迹
- **PVE 守护状态**：`DONE_VERIFIED_STOPPED 2026-12-07T04:56:42Z`；`colab-as catclever sessions` 确认 **0 active sessions / 0.00 CU/hr**，余额 `1248.82 CU`（全程总消耗 `12.72 CU`，含首轮 rclone 403 自动止损 `0.36 CU`）。
- **Google Drive 落盘**：
  - `gdrive_catclever:hollyshit/checkpoints/p2_v3/translator_32d_best/`（`translator_32d.safetensors`, `translator_32d.pt`, `translator_32d_meta.json`）
  - `gdrive_catclever:hollyshit/evals/p4_v3_50k/`（`phase4_v3_holographic_report.json`, `phase4_v3_holographic_report.md`, `phase4_v3_*.pt`, `p2_p4_v3_run.log`）
- **本地权重与报告**：
  - `checkpoints/p2_v3/translator_32d_best/`（已拉取并完成 Apple Silicon MLX 实权验收）
  - 知识库已沉淀：`kb/phase2_v3_seal_and_phase4_gate3_ablation_091.md` 与反模式 `kb/graveyard/grave_holo_unfold_dpi_bottleneck_091.md`。
