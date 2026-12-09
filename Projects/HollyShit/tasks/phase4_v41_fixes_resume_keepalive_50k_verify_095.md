---
id: phase4_v41_fixes_resume_keepalive_50k_verify_095
title: Phase 4 v4.1 三项修复、3000 步滚动断点续训、PVE 保活与 50k 验收 (#095)
status: completed
priority: high
tags:
- phase4
- v4.1
- resume
- keepalive
- 50k-verify
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 4 v4.1 三项修复、3000 步滚动断点续训、PVE 保活与 50k 验收 (#095)

## 任务目标与背景
Repair the 3 concrete issues found in #094 (AnchorV4ChunkLengthPredictor F.normalize scale invariance, target-conditioned anti-stutter soft-collision loss on Translator32D logits where gt[i]!=gt[i+1], and ExactSpanPointer32D rarity/alignment supervision with a_ids), add 3,000-step rolling resume checkpointing + Drive auto-resume, add 5-min lightweight kernel keepalive in PVE supervisor, and verify v4.1 (cavity arm) on 50k A100/L4 before 1.6M scaling.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### Track 1：质量与消融实测证据
1. **本地 CPU 单测（最终改动后单次通过）**：
   - `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest -v tests/test_phase4_v4_anchor_flow.py tests/test_verify_phase4_v4_anchor_50k.py`：**12/12 PASSED (`5.018s`)**
2. **Colab L4 50k `v4_k4_anchor_cavity` 复验（`steps=10000`, `batch=128`, `a5ae501`）**：
   - 零泄露验证：`max_slot_subspace_leak = 6.26e-07`
   - `CharAcc (Pred / Ora)`: `49.7% / 66.2%` (`Short=57.2%`, `Long=32.4%`, `BigramF1=0.608`, `OrderRet=0.774`)
   - `EntityRecall`: **`48.8% micro / 51.5% macro`**（`526/1078`，较 `#094 cavity 45.1%` 提升 **`+3.7 pp`**，`mean p_copy` 由 `0.119 -> 0.146`）
   - `RT z_god`: `0.865 raw / 0.802 wht`；`Val-1000 Sem R@1`: `94.9%` (`MRR=0.964`)
   - `Cavity85`（`alpha=0.85`）：`BigramF1 = 0.502`、`CharAcc = 32.8%`、`RT = 0.821`、**`Sem R@1 = 96.5%`**（较 `#094` `92.5%` 提升 `+4.0 pp`）
   - 露出两条新根因：`LenMAE=1.002`（`loss_len=0.1653`，因长度头直接用加噪球面向量而非 clean 向量计算长度损失）；`NonStut=97.6%`（`loss_stutter=0.0020 * 0.50 = 0.0010` 量级过弱）。

### Track 2：交付与算力追踪
- **GitHub Commit**：`a5ae501` (`main`, 4 files)
- **Drive 归档**：`gdrive_catclever:hollyshit/evals/p4_v41_anchor_50k/`（含 `resume_v4_k4_anchor_cavity.pt` `516.9 MB` 第 3k/6k/9k 滚动续训档、`phase4_v4_v4_k4_anchor_cavity.pt` `194.8 MB`、`arm_done_v4_k4_anchor_cavity.json`、报告与日志）
- **Colab 自动停机核验**：`/root/p4_v4_anchor.status = DONE_VERIFIED_STOPPED 2026-12-08T15:23:01Z`（23:23:01 +08:00），`Active assignments: 0`, `Usage rate: 0.00/hr`，余额 **`1223.56 CU`**（本轮消耗 **`2.96 CU`**）。
