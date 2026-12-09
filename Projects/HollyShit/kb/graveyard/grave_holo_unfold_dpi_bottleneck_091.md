---
title: 反模式：冻结 Unfolder 展开单向量 z_god（holo_unfold）不升反降 (#091)
description: Frozen god_unfolder_v4(z_god) conditioning (holo_unfold) regressed vs
  flat_zgod (-0.61 pp CharAcc, -0.77 pp BigramF1, -1.80 pp Cavity a=0.85) due to Data
  Processing Inequality and unfolder noise; never scale naive holo_unfold to 1.6M
  Phase 4.
date: '2026-12-07'
---

# 反模式：将冻结的 `god_unfolder_v4(z_god)` 作为 Left Brain 的 `holo_unfold` 条件无法突破单向量信息瓶颈

- **来源实验**: `#091` Gate 3 Phase 4 v3 50k 三臂消融（A100, `seed=42`, `corpus_planb_50k.jsonl`, 10k steps）。
- **实证失败数据**:
  - `holo_unfold` (`z_god` + 冻结 `P0 v4 Unfolder` 展开的 8 L1 + 16 L2 槽位): Val `CharAcc = 31.69% / 37.01% Ora`, `Long 11.33%`, `BigramF1 = 39.36%`, `OrderRet = 0.605`, `RoleSwap = 0.0%`, `Cavity a=0.85 BigramF1 = 24.38%`。
  - `flat_zgod` (仅使用单一 `z_god`): Val `CharAcc = 32.30% / 37.34% Ora`, `Long 11.89%`, `BigramF1 = 40.13%`, `OrderRet = 0.609`, `RoleSwap = 0.0%`, `Cavity a=0.85 BigramF1 = 26.18%`。
  - 同场对照 `oracle_h_tokens` (`P_perp(h)` 严格剔除 32-D 字符子空间后的 992-D 序列): `CharAcc = 57.44% / 74.61% Ora`, `Long 34.16% (Ora 48.1%)`, `BigramF1 = 84.40%`, `OrderRet = 0.911`, `Cavity a=0.85 BigramF1 = 77.76%`。
- **根因（数据处理不等式 + 误差放大）**:
  1. 确定性冻结映射 `z_god -> 25 slots` 严格受数据处理不等式约束，**不可能增加任何超越 1024-D 单向量 `z_god` 的互信息**。
  2. `god_unfolder_v4` 在 held-out 集上仅有 ~72–74% gate 准确率与 `PosMAE=0.156`，在空腔扰动 `alpha=0.85` 下 `Noisy Unfold PosMAE` 恶化到 `0.1275`，导致 25 个带噪槽位反而稀释了 Left Brain 的 Cross-Attention，在所有核心指标上弱于 `flat_zgod`。
- **红线禁令**:
  - **禁止**在未提升右脑→左脑接口带宽（例如从单 `z_god` 升级为真正的端到端多槽位/多向量语义记忆阵列，或给左脑引入强自回归/因果语言先验与合理评估目标）之前，直接把 `holo_unfold` 方案放大到 1.6M 全量语料训练 Phase 4。
  - **同时记录运维陷阱**：在 Colab 上使用 `rclone` 公共默认 `client_id` 必须外包指数退避重试 + `--drive-pacer-min-sleep 150ms` + 合并拉取，否则 `couldn't find root directory ID` 瞬时 403 会直接中断任务。
