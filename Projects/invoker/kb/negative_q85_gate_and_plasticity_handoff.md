---
title: 'Cartridge #007 单系数动态门槛敏化实证与 Invoker 方案 C 移交边界'
description: '记录 Cartridge #007 验证的单系数 theta_t 基线数据与负向 q85_neutral 跨零门控物理规律，并正式确立
  Mechanism-vs-Policy 边界：Cartridge 冻结最小硬件原语，复杂多时间尺度衰减巩固、侧向对冲抑制、防自激闭环与 M_world 耦合移交
  invoker 方案 C。'
date: '2026-11-28'
domain: architecture-ops
---

# Cartridge #007 单系数动态门槛敏化实证与 Invoker 方案 C 移交边界

**日期**: 2026-11-28
**来源任务**: `Cartridge` 项目 `#007` (`living_cartridge_dynamic_threshold_plasticity_007`) -> 移交 `Invoker` 方案 C (`#013` / 复杂可塑性动力学线)

---

## 1. 机制与策略边界定案（Mechanism vs. Policy）

- **Cartridge（方案 A）收敛边界**：仅保留并冻结底层执行原语（最小硬件寄存器）：
  $$\theta_{\text{eff}, j} = \theta_{\text{base}, j} - s_t \cdot G_j, \quad G_j = \max(\theta_{\text{base}, j} - q_{85, \text{neutral}, j}, 0)$$
  静态整书书魂卡带默认关闭复杂自演化启发式（`"plasticity": {"gamma": 0.70, "initial_warmth": 0.0, "auto_trigger": false}`），仅按给定标量 $s_t \in [0, 1]$ 执行门控计算。
- **Invoker（方案 C）承接范围**：所有超出单系数指数衰减 $s_t = \gamma s_{t-1}$ 的复杂神经动力学策略均收归 `invoker` 原研：
  1. **快/慢双时间尺度记忆巩固与再强化**（瞬时余温 vs 长期创伤/羁绊潜伏基底，及二次触发不应期）；
  2. **正负情绪特征侧向对冲抑制（Lateral Inhibition）**（例如正向安抚特征主动冲刷戒备余温，避免多轨道分裂叠加）；
  3. **多轮闭环防自激相图边界**（避免模型上一轮生成内容留在上下文中导致下一轮自我共振锁死 $s_t = 1.0$）；
  4. **与 `#014 M_world` 跨层条件突触桥耦合**（未来收敛后仅向 `Cartridge` 导出声明式矩阵与参数）。

---

## 2. 冻结母炉上的负向 `q85_neutral` 跨零门控物理实证（`Qwen/Qwen3-8B` 8-bit MLX）

### 2.1 负 `b_enc` 下的零点穿越物理
- 在 `Qwen-Scope W64K L15/L18`（`apply_b_dec_to_input=False`）与 `PP-MSAE L18 B_content` 上，因预训练 SAE 带有负向 `b_enc`，中性语料预激活 85 分位数 $q_{85, \text{neutral}}$ 显著为负：
  - `Qwen-Scope W64K L15`：$q_{85,\text{neutral,mean}} = -1.1026$（协议 A）/ $-2.0450$（协议 B）；
  - `Qwen-Scope W64K L18`：$q_{85,\text{neutral,mean}} = -1.4952$（协议 A）/ $-2.6295$（协议 B）；
  - `PP-MSAE L18 B_content`：$q_{85,\text{neutral,mean}} = -2.6239$。
- 当敏化开启（$s_t > 0$）时，$\theta_{\text{eff}, j} = \theta_{\text{base}, j} - s_t G_j$ **合法穿过零点进入负值区**（代数上严格等价于正向偏置预激活 $z_j + s_t G_j > \theta_{\text{base}, j}$）。
- **门控核必改契约**：敏化态（`warmth_s > 0` 且存在 `sensitivity_G_pos`）必须采用 `active_pos = pre_pos > theta_eff_pos`，**严禁**使用 `relu(pre_pos) > theta_eff` 或 `& (pre_pos > 0)`，否则会把刚刚跨过负向敏化门槛的隐含激发特征全部截断归零；当 $s_t = 0$ 时严格退化为静态 `(pre_pos > theta_pos) & (pre_pos > 0)`。

### 2.2 `#012` 实验 4（「邻居送橘子」失忆协议）对比基准数据
在 `Cartridge` 以两层 `Qwen-Scope W64K (L15 + L18)`（均使用 `B_content`/全字典正向门控，`gamma=0.60`，第一幕触发后调用 `induce_amnesia()` 彻底清空对话上下文）实测结果：
- **协议 A（人际背刺冲击 $\to$ 失忆 $\to$「对门邻居送橘子」等 3 条中性社交试探）**：
  - 峰值（$s_0 = 1.0$）：`WMT21 ppl_ratio = 1.1739 <= 1.25`，各轮 `rep4 <= 0.00649 <= 0.02`，正交 Python `asyncio` 问题 **0 泄漏**；
  - `Pure c_t v1`（纯调水位 `||Δc_t||_2 = 49.26 -> 29.55 -> 17.73 -> 6.38`）：`mean_active_feature_rate` 全程锁死在 **`0.24%`**，`t=4` 戒备母题命中率归零；
  - `Dynamic theta_t v2`（`s_t = 1.00 -> 0.60 -> 0.36 -> 0.13`）：`mean_active_feature_rate` 跃升 **72×** 至 **`17.31% -> 4.27% -> 1.32% -> 0.41%`**，戒备母题命中率 **`0.67 -> 1.00 -> 0.67 -> 0.67`**，并在生成中呈现出连续平滑的心理防线退火曲线。
- **协议 B（柑橘情景记忆 $\to$ 失忆 $\to$ 3 条中性下午茶/果盘/水果摊提问）**：
  - 峰值（$s_0 = 1.0$）：`WMT21 ppl_ratio = 1.1338 <= 1.25`，`rep4 = 0.0`，正交代码问题 **0 柑橘词泄漏**；
  - `mean_active_feature_rate` 由 `Pure c_t v1` 冻结的 `3.50%` 提升至 **`29.84% -> 10.89% -> 6.30% -> 4.27%`**，失忆后 `t=0` 中性饮食问答由 `Baseline` 的 `0/3` 柑橘属提升至 `3/3` 全柑橘属偏向，并随 `s_4 = 0.13` 回落。
