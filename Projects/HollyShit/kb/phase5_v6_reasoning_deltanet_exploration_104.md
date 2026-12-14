---
title: Phase 5 v6 推理右脑（GatedDeltaNet）四门消融验证报告 (#104)
description: Phase 5 v6 受控三臂四门消融报告（Mac MPS 900步）：GatedDeltaNet+逐拍预填充将多实体检索从 23.3%
  提至 85.0% (+61.7pp)，但 2-hop 多跳 (~50%) 与 KnowledgeSelector (loss=1.175 导致精确数字/专名搬运失效)
  为下一步待攻克卡点。
date: '2026-12-14'
---

## 1. 任务目标与对照设计（Phase 5 v6 受控三臂四门验证）

为解决 Phase 5 v5 (`#101`) 暴露的“均值空腔池化导致多实体串台、无显式推理态、中文与指令遵循弱”等问题，在不动任何 `phase4_v43_*`、`phase5_v5_*` 与 `training/core/*` 的前提下，于本地 Mac MPS（零 CU 消耗）构建并验证三套参数严格对齐（Arm B vs Arm A 仅差 `0.006% < 2%`）的纯 `z_god` 右脑推理架构：

1. **Control (`v5_mamba_pooled`, 15,234,663 params)**：复现旧版 v5 均值池化输入 (`_pool_prompt_ctx_raw`) + 无 `<think>`。
2. **Arm A (`gated_deltanet_pure`, 17,141,831 params)**：0% Transformer self-attention。纯线性状态空间 `GatedDeltaNetStreamV6` 逐拍因果预填充 prompt 事实与问题（`_encode_prompt_and_prefill`），辅以无位置偏置的只读 `PromptCrossReadoutV6`（严守 `#039`/`#040`），外加双相 `<think>` → `<answer>` 与自适应 `need_think` / `think_stop` 门控。
3. **Arm B (`gated_deltanet_hybrid1`, 17,140,751 params)**：Arm A 基础上仅增加 **1 个** 跨全序列共享的因果检索头 `SharedBeatRetrievalHeadV6`（与 Arm A 参数差 `0.006%`）。

闭环验证通过冻结 P1 v3 (`checkpoints/p1_v3/charencoder_pt_v3_best`) 与 `#098` 1.6M 左脑 `SimplexFlowBrocaV43`（`K=4` Best-of-K）完成；所有评测样本实体/模板严格未见（`train_items=1800, val_items=240, steps=900, d_model=256`）。

---

## 2. 定量对比记分板（Mac MPS, 900 steps）

| 指标 | Control (`v5_mamba_pooled`) | Arm A (`gated_deltanet_pure`) | Arm B (`gated_deltanet_hybrid1`) |
|---|---:|---:|---:|
| 参数量 / 训练耗时 | 15,234,663 / 583.36s | 17,141,831 / 580.54s | 17,140,751 / 725.42s |
| `loss_total` / `loss_selector` | 1.9407 / 1.1743 | **1.4173** / 1.1757 | 1.5111 / 1.1759 |
| Gate 1 潜在 R@1 (wht / raw) | 23.3% / 26.7% | **85.0%** / **85.0%** | 78.3% / 75.0% |
| Gate 1 边界 Margin (wht) | -0.0351 | **+0.0894** | +0.0780 |
| Gate 1 闭环精确命中 / 串台 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% |
| Gate 2A 多跳链式 R@1 (Margin) | 45.0% (-0.0033) | 48.3% (-0.0035) | **51.7%** (-0.0029) |
| Gate 2B 状态覆写 R@1 (Margin) | 100.0% (+0.1272) | 100.0% (+0.0923) | 100.0% (+0.1048) |
| Gate 2 闭环精确率 (含 2A 2-hop) | 0.0% (0.0%) | 0.0% (0.0%) | **6.2% (12.5%, n=1/8)** |
| Gate 3 路由 F1 / `<think>` 因果增益 | 1.000 / +0.0 pp | 1.000 / +0.0 pp | 0.994 / **+6.2 pp** |

- 自动化脚本裁决：`arm_a_score_pp=49.44, arm_b_score_pp=52.64`（`+3.19 pp`），选出 `gated_deltanet_hybrid1`。
- 单元测试验证：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` 5/5 全部通过。

---

## 3. 核心结论与深层瓶颈诊断（严禁误判 `Arm B` 统计噪声）

1. **逐拍顺序预填充 + GatedDeltaNet 彻底攻克了多实体均值串台（最大突破）**：
   - 旧版 `v5_mamba_pooled` 在 3 个对称结构竞争实体（Gate 1）上 R@1 仅 `23.3%`（`margin=-0.0351`，低于 `33.3%` 随机猜），证明池化输入 `ctx` 必然在均值空腔内混叠实体绑定关系；
   - **纯线性的 Arm A (`gated_deltanet_pure`) 直接跃升至 `85.0% R@1`（`+61.7 pp`, `margin=+0.0894`）**，且无需任何 Transformer self-attention，训练反比 Arm B 快 ~25%（`580.5s vs 725.4s`），在 `loss_total` (`1.4173 vs 1.5111`) 与 Gate 1 (`85.0% vs 78.3%`) 上均反超 Arm B。

2. **为什么不应盲从脚本自动裁决的“Arm B 胜出”**：
   - Arm B 领先源自闭环 Gate 2A 仅有 `n=8` 条测试中命中 `1/8` (`12.5%` vs `0/8`)，属于小样本统计波动。
   - 在真正的潜空间多跳检索指标（Gate 2A R@1: `48.3%` vs `51.7%`, `margin` 均为负 `-0.003`）上，**Arm A 和 Arm B 均未真正学会未见多跳推理**。

3. **三大真实卡点（代码级根因定位）**：
   - **卡点 1（单向因果 Prompt 预填充导致 2-hop 绑定盲区）**：`_encode_prompt_and_prefill` 将 `[fact_0, ..., fact_n, query]` 仅做单向因果扫描，读到早期 `fact_0` 时模型还不知道问题关注哪个实体，仅在 `micro_stream` 末端输出单向量 `h_prefill` 去做一次 `PromptCrossReadoutV6`；对于先出边还是先出查询敏感的 2-hop 链路（`索引A -> 节点B -> 状态C`），单 pass 因果编码 + 2 层 `d_model=256` 容量远不足以完成高阶关系跳转。后续应引入 **Prompt 前缀双向交互编码（仅针对用户 Prompt 段，或 2-pass/双向 GatedDeltaNet + 查询驱动的多轮迭代 `PromptCrossReadoutV6`）**。
   - **卡点 2（`KnowledgeSelectorV5` 未收敛，`loss_selector ≈ 1.175` 原地踏步）**：虽然 Arm A 潜空间 R@1 已达 `85.0%`（语义与目标句极近），闭环 Exact Hit% 仍为 `0.0%`——原因正是 `loss_selector` 在 900 步内几乎未下降，导致 `select_and_pack` 未能把未见专名/数字（如 `415`、`295`、`路由Kappa`）稳定送进左脑指针池 `A_active`，`#098` 左脑只能按概率近似吐出错误数字或乱码专名（如 `360`、`520`、`e平era`）。
   - **卡点 3（闭环解码瓶颈）**：即便左脑 `#098` 训练过通用中英文，未见合成数字与随机标识符高度依赖 `KnowledgeSelector` 的精确搬运信号；`selector` 对齐损失权重（当前 `0.30`）或训练预热策略需单独强化验证。
