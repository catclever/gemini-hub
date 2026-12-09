---
id: false_free_will_dynamic_threshold_poc_013
title: 验证动态门槛敏化 (theta_t = theta_base - s_t * G_j) 的邻居送橘子失忆留痕实验
status: completed
priority: high
tags:
- scheme-c
- dynamic-threshold
- poc
session: null
---

# 验证动态门槛敏化 (theta_t = theta_base - s_t * G_j) 的邻居送橘子失忆留痕实验

## 任务目标与背景
基于 `#012` 实验 4 的否定证据（仅调 `c_t` 时 `||c_t - c_base||_2` 在 4 步内从 `81.46 -> 29.33 -> 6.33 -> 0.0` 被门控吞噬），在 `invoker` 实验台建立可控的动态门槛敏化 PoC：

1. 在 `Qwen3-8B` + `Qwen-Scope` / `PP-MSAE` 冻结母炉上计算特征库基准门槛 `theta_base_j` 与中性语料 85 分位 `q85_neutral_j`，导出敏化偏移方向 `G_j = theta_base_j - q85_neutral_j`。
2. 构造「邻居送橘子」双阶段对照探针（阶段一触发情景记忆更新 `s_t`，阶段二彻底从 Prompt 抹除该记忆句，按 `s_t = gamma * s_{t-1}` 演化 `theta_t_j = theta_base_j - s_t * G_j`）。
3. 对比基线、纯 `c_t` 与 `theta_t` 方案下的隐藏特征激活持续率、目标意象概率与无伤指标（`WMT21 ppl_ratio`、`rep4`），为 `Cartridge` 方案 A 提供可直接复用的数值配方。

## 实施要点
- **实证复用与防重复立项**：单标量动态门槛敏化机制（`theta_eff = theta_base - s_t * G_j`、`G_j = max(theta_base_j - q85_neutral_j, 0)`）及负向 `q85_neutral` 跨零门控物理规律已由下游 `Cartridge #007` 在同款冻结母炉上率先完成实测闭环并回传 `invoker`。
- **Mechanism-vs-Policy 边界与源码承接**：本任务按 2026-11-29 路线 A 与 2026-12-01「双引擎机身 × 四真槽卡带」分工定案独立核销归档；单标量门控原语在 `magician` 仓库的代码落位正式移交 `#015`（`orrery/afterglow.py` Stage-0）与多通道动力学一并实现。

## 交付验收清单
- [x] 验证 `Qwen-Scope W64K L15/L18` 与 `PP-MSAE L18 B_content` 上负向 `q85_neutral` 跨零门控律（敏化态使用 `pre_pos > theta_eff_pos`，禁止 `relu` / `pre_pos > 0` 截断）
- [x] 完成「邻居送橘子」（协议 A）与「柑橘情景记忆」（协议 B）双阶段失忆留痕与无伤指标对照实测（复核并吸收下游 `Cartridge #007` 实测凭证）
- [x] 沉淀规范知识卡 `kb/negative_q85_gate_and_plasticity_handoff.md`，并将 `magician` 源码落位（`orrery/afterglow.py` Stage-0）正式移交 `#015`

## 下游先验基线与移交回执（2026-11-28 · 来自 Cartridge `#007`）
- **关联知识卡**：`kb/negative_q85_gate_and_plasticity_handoff.md`
- **已验证物理基线**（`Qwen/Qwen3-8B` `8.500 bpw` MLX + `Qwen-Scope W64K L15/L18`，`gamma=0.60`）：
  1. 负向 `q85_neutral` 物理发现：`L15/L18` 上 $q_{85,\text{neutral}} \approx -1.10 \sim -2.63$；敏化态门控必须采用 `pre_pos > theta_eff_pos`（不能再用 `relu(pre_pos)` 截断负向跨零预激活）。
  2. 协议 A（人际背刺 $\to$ 清空上下文 $\to$「邻居送橘子」）：`Pure c_t v1` 激活率死锁 `0.24%`，`Dynamic theta_t v2` 激活率 **72×** 跃升至 `17.31% -> 4.27% -> 1.32% -> 0.41%`，峰值 `WMT21 ppl_ratio = 1.1739 <= 1.25`，`rep4 <= 0.00649`。
  3. 协议 B（橘子情景记忆 $\to$ 清空上下文 $\to$ 中性果盘提问）：`Dynamic theta_t v2` 激活率 `29.84% -> 10.89% -> 6.30% -> 4.27%`（vs `Pure c_t v1` 冻结 `3.50%`），峰值 `WMT21 ppl_ratio = 1.1338 <= 1.25`。
- **分工确认**：`Cartridge` 已将运行时冻结在最小硬件寄存器 `theta_eff = theta_base - s_t * G_j`，`#013` 可直接复用该组配比与负 `q85_neutral` 基准展开深度动力学研究。
- **路线 A 收编说明（2026-11-29）**：按路线 A（先 `#014 M_world` -> 再 `#015` 全四支柱），本卡已验证的单标量负向 `q85_neutral` 门控基线将在 `#015` Stage-0 迁入 `magician` 源码，不再单独重复立项重跑。

## 验证结论
1. **质量与功能实证（复用下游 `Cartridge #007` 实测凭证，不重复重跑）**：
   - **底座与门控律**：`Qwen/Qwen3-8B`（`8.500 bpw` MLX）+ `Qwen-Scope W64K L15/L18`（`apply_b_dec_to_input=False`，`gamma=0.60`），实测 $q_{85,\text{neutral,mean}} \in [-2.6295, -1.1026]$，确认敏化态跨零门控 `active_pos = pre_pos > theta_eff_pos`（`s_t = 0` 时退化为 `(pre_pos > theta_pos) & (pre_pos > 0)`）。
   - **协议 A（人际背刺 → 失忆 → 邻居送橘子）**：`mean_active_feature_rate` 较纯 `c_t`（死锁 `0.24%`）跃升 **72×** 至 `17.31% -> 4.27% -> 1.32% -> 0.41%`，戒备母题命中率 `0.67 -> 1.00 -> 0.67 -> 0.67`；峰值 `WMT21 ppl_ratio = 1.1739 <= 1.25`，`rep4 <= 0.00649 <= 0.02`，正交 Python `asyncio` 问题 **0 泄漏**。
   - **协议 B（柑橘情景记忆 → 失忆 → 中性果盘提问）**：`mean_active_feature_rate` 由纯 `c_t` 冻结的 `3.50%` 升至 `29.84% -> 10.89% -> 6.30% -> 4.27%`，失忆后 `t=0` 柑橘属命中 `3/3`（基线 `0/3`）；峰值 `WMT21 ppl_ratio = 1.1338 <= 1.25`，`rep4 = 0.0`，正交代码问题 **0 泄漏**。
2. **归档与交接流向**：
   - **核销归档会话**：`conversation://b856683c-851a-400f-8107-aacbb5d5d8ab`（2026-12-01，纯看板核销归档，无本仓库源码变更）。
   - **知识库沉淀**：`kb/negative_q85_gate_and_plasticity_handoff.md`、`kb/chassis_afterglow_and_attitude_handoff_charter.md`。
   - **源码承接目标**：单标量负向 `q85_neutral` 门控基线的 `magician` 代码落地正式移交 `#015`（`multi_timescale_synaptic_plasticity_dynamics_015`）Stage-0，在创建 `orrery/afterglow.py` 时一并实现。
