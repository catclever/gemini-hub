---
title: Phase 5 v6 第二轮纯线性 Arm A 精修实测与诊断 (#105)
description: 'Phase 5 v6 第二轮纯线性 Arm A (GatedDeltaNet) 对照结论：抗噪 Selector + 完整短句池将 A_active
  覆盖率从 80.3% 提至 99.1% (Gate1 100%)，cos_tgt 全项上升且 G1 Hit 破零(12.5%)；但 Bi-GatedDeltaNet
  双向混叠拉低 G1 R@1 (85%->71.7%) 且 G2A 多跳仍卡在 51.7%，同时揭示 cos_tgt_wht=0.60~0.67 距 #098 精确数字搬运门限
  (~0.85) 仍有差距。'
date: '2026-12-14'
---

## 1. `#098` 左脑复制与容错探针基线（CPU 实测）

在改动右脑前先独立探针验证了 `#098` 1.6M 左脑（`SimplexFlowBrocaV43`, `K=4`）在严格未见实体上的精确上限：
- **GT `曜石光电负责刷新路由，指标为535。`（精确 `z_god`）**：
  - 给足 `A_active`（完整 Prompt 候选池）：输出 **`曜石光电负责刷新路由，指标为535。`**（100% 逐字命中）；
  - 空 `A_active`：输出退化为 **`光亮电路于责路线负责，指标为535。`**（专名全部幻觉）。
- **容错测试（`缓存Sigma负责重建索引，指标为415。` + 全池 `A_active`）**：`alpha=1.00 -> 缓存Sigma负责重建`，`alpha=0.70 -> 责建缓存Sigma)`（专名仍在，但数字需更高精度 `z_god` 才保得住）。

---

## 2. 第二轮 Mac MPS 对照结果（R1 vs R2，900 steps / `d_model=256` / 严格未见验证集 `240` 条）

> 代码：[phase5_v6_reasoning_deltanet.py](file:///Users/kael/workbench/HollyShit/model/phase5_v6_reasoning_deltanet.py) · [verify_phase5_v6_reasoning_ablation.py](file:///Users/kael/workbench/HollyShit/evals/verify_phase5_v6_reasoning_ablation.py) · 单测 `7/7 PASS`（`4.336s`）

| 指标 | `gated_deltanet_pure` (R1 基线) | `gated_deltanet_pure_r2` (R2 精修) | 变化 |
|---|---:|---:|---|
| 参数量 / MPS 训练耗时 | 17,141,831 / 637.21s | 19,518,039 / **608.23s** | +13.9% 参数 / 更稳更快 |
| **`loss_selector` (final)** | 1.1759 | **0.8633** | **-26.6%**（明显收敛） |
| 闭环 `selector_top1_hit` / `top6_recall` | 68.4% / 93.9% | **75.4% / 100.0%** | +7.0 pp / **+6.1 pp** |
| **闭环 `A_active` 目标词覆盖率** | 80.3% (Gate1: **50.0%**) | **99.1% (Gate1: 100.0%)** | **+18.8 pp (Gate1 +50 pp)** |
| **Gate 1 闭环精确命中 / 串台** | 0.0% / 0.0% | **12.5% / 0.0%** | **首次破零 (`n=1/8`)** |
| **Gate 1 / 2A / 2B `cos_tgt_wht`** | 0.560 / 0.659 / 0.721 | **0.604 / 0.671 / 0.771** | **全项上升 (`+0.012~+0.050`)** |
| Gate 1 R@1 (wht / raw) | **85.0% / 83.3%** | 71.7% / 71.7% | -13.3 pp |
| Gate 2A 多跳 R@1 (wht) | 48.3% (`margin -0.0041`) | **51.7%** (`margin -0.0042`) | +3.4 pp（仍在 50% 附近） |
| Gate 2B 覆写 R@1 / 路由 F1 | 100.0% / 1.000 | 100.0% / 1.000 | 稳定保持 |

---

## 3. 第二轮诊断结论：Selector 已打通，真正物理上限暴露

1. **搬运链路已实质修通**：在轨扰动查询训练 + `sel_hidden_proj` + `build_clause_intact_knowledge_pool(max_span_tokens=28)` 将闭环 Gate 1 `A_active` 目标覆盖率从 **50.0% 拉到 100.0%**（总覆盖 `99.1%`），`loss_selector` 跌破 0.87，`Gate 1 Hit%` 首次从 `0%` 升至 `12.5%`。
2. **为什么全流程闭环精度仍然很低，以及 `G2A` 仍卡在 `51.7%`？——三大硬墙已完全显影**：
   - **墙 1（流匹配方向精度 `cos_tgt_wht` 只有 `0.60~0.67`）**：即使 `A_active` 100% 给对了，右脑在 900 步 / `d_model=256` 下输出的 `z_god` 在白化空间与真值余弦仅 `0.604`（物理空间 `0.694`），低于 `#098` 左脑稳妥搬运数字/生僻专名所需的 `alpha >= 0.80~0.85` 球冠，导致闭环输出数字仍漂移（如 `415->340`, `295->520`）。
   - **墙 2（`Bi-GatedDeltaNet` 双向串混拉低 Gate 1 辨别率 `85.0% -> 71.7%`）**：双向扫描整个 `[prompt_beats]` 后写入统一 `H_prompt`，提升了整体句模板相似度（`cos_tgt_wht +0.044`），却使不同实体的特征向量发生平滑串混，导致 Gate 1 候选辨别 R@1 下降；同时 2-hop 多跳在单层 `256` 维线性矩阵里依然发生键-值容量拥挤（`G2A R1 = 51.7%`）。
   - **墙 3（纯线性状态空间 vs 注意力的本质分工启发）**：`Arm A` 单向因果 `GatedDeltaNet` + 原版只读无混淆 `PromptCrossReadoutV6` 在 Gate 1 实体隔离上本就是 `85.0%`（非常干净），多跳 `2-hop` 之所以卡在 ~50%，核心可能是**多跳需要“按当前查询键显式匹配边（Iterative Content-Addressable Hop Lookup）”或更高步数/维度下的多步思考迭代**，而不是把多个 Fact 混在一个双向线性状态里做平滑平均。
