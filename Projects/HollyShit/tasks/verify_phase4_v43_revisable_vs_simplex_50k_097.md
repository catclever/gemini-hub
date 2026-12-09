---
id: verify_phase4_v43_revisable_vs_simplex_50k_097
title: Phase 4 v4.3 纯 z_god 双臂对照（可修正 32-D Flow vs 8000 维概率单纯形 Flow）50k 验毒实验 (#097)
status: completed
priority: high
tags:
- phase4
- pure-zgod
- v4.3
- simplex-flow
- revisable-anchor
- 50k-verify
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 4 v4.3 纯 z_god 双臂对照（可修正 32-D Flow vs 8000 维概率单纯形 Flow）50k 验毒实验 (#097)

## 任务目标与背景
Controlled two-arm 50k pure-z_god verification (num_sem_slots=0, max_chunk_chars=12, target_chunk_chars=10, cavity_aug_prob=0.15 on Flow only, clean length head, stutter_weight=15.0, 4 rounds x 6 ODE steps = 24 steps, 12% locked-char revision training):
- Arm A (v43_32d_revisable): 32-D pure-z_god Flow with exact physical 32-D prototype snapping on locked chars, locked-only self-conditioning (no averaged x1_pred on unlocked slots), SDEdit warm-start (t_warm=0.50), and Mask-Predict global top-K_r revisable locking.
- Arm B (v43_simplex_flow): Continuous Flow Matching on the 8,000-D vocabulary probability simplex (z_t = (1-t)*eps + t*(4.0*e_y), p_t = softmax(z_t/0.20), exact pointer-generator copy mixing on Delta^{V-1}, pure CE + stutter loss, locked-only SC, warm-start t_warm=0.35, exact vertex snapping & Mask-Predict global top-K_r revisable locking).
Compare directly against #096 pure_zgod_12 on Train[:200], 3-Axis Paraphrase Scorecard, Cavity85, revision count telemetry, and 12 side-by-side Val examples.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### Track 1: 质量验证（单测 + Colab L4 50k 双臂实测）
- **单元测试（单次执行复用 Part A/B 实测证据）**:
  - `tests/test_phase4_v43_simplex_flow.py`: **5/5 PASSED in 0.193s**
  - `tests/test_verify_phase4_v43_50k.py`: **3/3 PASSED in 5.060s**
  - 合计 **8/8 PASSED**，零既有文件修改。
- **Colab L4 50k 双臂实测（100% 纯 `z_god`、`uses_h_perp_slots=False`、`max_chunk_chars=12`、`stutter_weight=15.0`、`locked_corrupt_prob=0.12`、4 轮 × 6 步 ODE，1,000 Unseen Val）**:
  - **Arm A (`v43_32d_revisable`) — NO-GO**: `Train[:200] 44.8%`, `CharAcc 37.1% / 46.4% Ora`, `Short 43.8%`, `Long 21.7%`, `BigramF1 0.439 (Long 0.341)`, `OrderRet 0.641`, `RT z_god 0.793 / 0.697`, `Val-1000 Sem R@1 87.7% (MRR 0.910)`, `EntityRecall 19.8%`, `Cavity85 0.314 (Sem R@1 86.5%)`, `NonStut 98.6%`, `Rev/Beat 0.50`, `LenMAE 1.10`.
  - **Arm B (`v43_simplex_flow`, 8,000-D 概率单纯形连续流) — GO（纯 `z_god` 首次 GO！）**: `Train[:200] 72.7% (+27.9 pp)`, `CharAcc 50.3% / 66.3% Ora (+19.9 pp)`, `Short 57.3%`, `Long 34.3%`, `BigramF1 0.656 (Long 0.560)`, `OrderRet 0.759`, `RT z_god 0.937 / 0.908`, `Val-1000 Sem R@1 98.4% (R@5 99.8%, MRR 0.990)`, `EntityRecall 39.3% / 41.8% macro (424/1078)`, `Cavity85 Bigram 0.504 / RT 0.901 / Sem R@1 99.5%` (`alpha=0.70` 仍 `98.0%`, `alpha=0.55` 仍 `93.0%`), `NonStut 99.2% (PASS >=99%)`, `Role-Swap SemDiscAcc 70.0% (+0.0100) / BigramF1 0.148`, `Rev/Beat 0.82`, `LenMAE 1.09`.
  - **Arm B 消融单调正向**: `1-round (1x16)` (`49.8% / 0.633 BigramF1 / 35.9% EntRec / 98.8% NonStut`) → `4-round norev` (`50.3% / 0.651 / 39.1% / 99.1%`) → `4-round rev` (`50.3% / 0.656 / 39.3% / 99.2%`).

### Track 2: 交付与运行审计轨迹
- **Git Commit**: `6e34790`（已推送至 `origin/main`，新增 4 文件 `+2789` 行）。
- **Colab 运行与停机验收**: NVIDIA L4（Round 5 抢卡成功，中途 1 次 L4 闪断经 3,000 步 Drive 断点 `resume_v43_32d_revisable.pt` 532.2 MB 无缝续训；Arm A `3096.3s` + Arm B `3099.0s`），停机标记 `DONE_VERIFIED_STOPPED 2026-12-09T09:58:57Z`（北京时间 `17:58:57`），`colab-as sessions` / `usage` 实测 `0` 活跃会话、`0.00 CU/hr`，总消耗 **`6.15 CU`**（余额 `1218.04 -> 1211.89 CU`）。
- **Google Drive 归档**: `gdrive_catclever:hollyshit/evals/p4_v43_revisable_vs_simplex_50k/`。
- **知识库沉淀**: `kb/phase4_v43_revisable_vs_simplex_50k_097.md`。
