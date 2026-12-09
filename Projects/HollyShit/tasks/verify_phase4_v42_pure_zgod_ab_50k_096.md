---
id: verify_phase4_v42_pure_zgod_ab_50k_096
title: Phase 4 v4.2 纯 z_god 双臂对照（路线 A ≤24字 vs 路线 B ≤12字）50k 验毒实验 (#096)
status: completed
priority: high
tags:
- phase4
- pure-zgod
- v4.2
- ablation
- 50k-verify
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 4 v4.2 纯 z_god 双臂对照（路线 A ≤24字 vs 路线 B ≤12字）50k 验毒实验 (#096)

## 任务目标与背景
Remove h_perp K=4 input slots (100% pure z_god interface) and run a controlled two-arm 50k head-to-head verification on Colab A100/L4: Arm A (pure_zgod_24: <=24-char micro-beats with decoder-internal 4-phrase expansion + 4-round anchor locking + 32-D span pointer) vs Arm B (pure_zgod_12: <=12-char finer pure-z_god beats). Includes clean length-head supervision, stutter_weight=15.0, 3,000-step Drive rolling resume, and 5-min PVE keepalive.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### Track 1: 质量验证（单测 + Colab L4 50k 双臂实测）
- **单元测试（单次执行复用 dev 证据 + 合并后回归）**:
  - Draft 沙箱单测（`dev` 实测）: `pytest -q tests/test_phase4_v4_anchor_flow_task_096.py tests/test_verify_phase4_v4_anchor_50k.py tests/test_verify_phase4_v42_pure_zgod_50k.py` → **16/16 PASSED in 11.157s**。
  - Merge 后向后兼容回归: `pytest -q tests/test_verify_phase4_v4_anchor_50k.py` → **4/4 PASSED in 4.721s**。
- **Colab L4 50k 双臂实测（`uses_h_perp_slots=False`, `stutter_weight=15.0`, `cavity_aug_prob=0.15`, 1,000 Unseen Val）**:
  - **`pure_zgod_24` (Arm A, 4-round, `MeanBeats=1.61`)**: `CharAcc 31.8% / 40.0% Ora`, `Short<=32 38.2%`, `Long 33-88 16.9%`, `BigramF1 0.410` (`Long 0.323`), `OrderRet 0.635`, `RT z_god 0.772 raw / 0.659 wht`, `Val-1000 Sem R@1 82.6% (MRR 0.875)`, `EntityRecall 21.8% micro / 23.9% macro (235/1078)`, `Cavity85 0.328`, `NonStut 99.1% (PASS >=99%)`, `Train[:200] 40.9%`, `LenMAE 1.35 (train loss_len 0.045)`, Role-Swap `SemDiscAcc 60.0% (margin +0.0045)`. **Verdict: NO-GO**.
  - **`pure_zgod_12` (Arm B, 4-round, `MeanBeats=2.97`)**: `CharAcc 38.0% / 47.3% Ora`, `Short<=32 44.9%`, `Long 33-88 22.3%`, `BigramF1 0.450` (`Long 0.357`), `OrderRet 0.666`, `RT z_god 0.783 raw / 0.681 wht`, `Val-1000 Sem R@1 87.1% (PASS >=85%, MRR 0.903)`, `EntityRecall 25.2% micro / 26.3% macro (272/1078)`, `Cavity85 0.333`, `NonStut 99.0% (PASS >=98%)`, `Train[:200] 44.7%`, `LenMAE 1.06 (train loss_len 0.035)`, Role-Swap `SemDiscAcc 40.0% (margin -0.0013)`. **Verdict: NO-GO**.
  - **1-round vs 4-round 消融**: 4-round 在两臂上均显著胜出（`Sem R@1 +4.9/+7.0 pp`, `EntityRecall +5.1/+5.8 pp`, `BigramF1 +0.034/+0.037`）。
  - **核心诊断**: 两项 v4.2 修复（`stutter_weight=15.0` → `NonStut 99.0%-99.1%`；clean `z_chunk` 长度监督 → `train loss_len 0.035-0.045`）全部生效，且 `pure_zgod_12` 刷新纯 `z_god` 纪录；但纯 `z_god` + 连续 32-D Flow 在非模板句（含 `Train[:200]`）仍出现严重汉字杂汤，根因是连续并行 Flow 在 1-to-many 改写分布下发生多模态均值碰撞。

### Track 2: 交付与运行审计轨迹
- **Git Commit**: `6939942`（已推送至 `origin/main`）。
- **Colab 运行与停机验收**: NVIDIA L4 单轮零断连完跑（`Arm A 3520.4s`, `Arm B 3289.5s`），停机标记 `DONE_VERIFIED_STOPPED 2026-12-09T05:00:57Z`（北京时间 `13:00:57`），`colab-as sessions` 与 `colab-as quota` 实测 `0` 活跃会话、`0.00 CU/hr`，双臂总消耗 **`5.52 CU`**（余额 `1223.56 -> 1218.04 CU`）。
- **Google Drive 归档**: `gdrive_catclever:hollyshit/evals/p4_v42_pure_zgod_50k/`（含 `phase4_v42_pure_zgod_24.pt` / `12.pt` 各 199.6 MB、`resume_*.pt` 各 531.1 MB、`phase4_v42_pure_zgod_report.md/.json`、`p4_v42_pure_zgod_run.log`）。
- **知识库沉淀**: `kb/phase4_v42_pure_zgod_ab_50k_096.md`。
