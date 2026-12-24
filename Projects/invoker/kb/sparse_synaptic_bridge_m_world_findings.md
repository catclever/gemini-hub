---
title: 方案 C 跨层稀疏条件突触桥 M_world 实证规律 (#014)
description: '记录 Task #014 在 Qwen/Qwen3-8B (8-bit MLX) 上焊接 L12(A+B)->L18(C) 稀疏条件突触桥
  M_world 的实测规律：过敏化 kappa>1 饱和教训、kappa=0.55+K_C=10 精准收敛配方、PP-MSAE B_content vs Qwen-Scope
  2x2 对照及 #015 耦合接口。'
date: '2026-11-29'
domain: substrate-sae-corpus
---

# 方案 C 跨层稀疏条件突触桥 `M_world` 实证规律 (`#014`)

**基线条件**：`Qwen/Qwen3-8B` 本地 Apple Silicon MLX `8-bit`（`8.500 bpw`，严禁 `4-bit`），流式加载 `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`（`L12` / `L18`, `apply_b_dec_to_input=False`）与 `winner_pp_msae_L18.safetensors`（严格锁定 `B_content [0:4096]`，`d_content_guard=4096`），零 `softplus` 托底，`max_delta_ratio = 0.22`。

---

## 1. 核心架构与因果保真机制 (`alchemy/sae_forge/synaptic_bridge.py`)

1. **严格因果上游汇聚（Zero Lookahead）**：
   - `L12` 仅做只读观测（hook 返回 `None`），对互斥前置因子切片 `A` 与 `B`（$I_A \cap I_B = \emptyset$）在非注意力汇聚位置计算前缀累积最大值 `cummax`（`seq_len > 1`），并在 `seq_len == 1` KV-Cache 解码步持续锁存更新 `(ctx_a, ctx_b)`；下次遇到 `seq_len > 1` 时自动复位。
2. **纯交叉稀疏突触矩阵 `M_world`（无一元偏置、无常数截距）**：
   - 仅基于外积 $\Phi_t = \operatorname{vec}(a_t \otimes b_t)$ 通过非负 ISTA + Top-8 硬剪枝拟合 `M_pos >= 0`（`2560` 参数仅 `80` 个非零项，**稀疏度 `96.875%`**）。
   - 门控输出 $s_{\text{bridge}} = \tanh(u_t / c_C^+) \cdot \mathbb{I}[\cdot > \text{deadzone}]$（`gate_deadzone=0.24`）；当 `max(s_bridge) <= 0.0` 时 `L18` **零开销直接短路**。
3. **下游 `L18` 负向 `q85_neutral` 跨零门控（复用 `Cartridge #007` 定律）**：
   - 在 `s_bridge > 0` 处按 $\theta_{\text{eff}} = \theta_{\text{base}} - \kappa \cdot s_{\text{bridge}} \cdot G_C$ 下调门槛并采用 `pre_pos > theta_eff`；`s_bridge == 0` 时严格退化为 `(pre_pos > theta_base) & (pre_pos > 0.0)`。

---

## 2. 关键工程发现：过敏化 `kappa > 1` 导致的范数帽稀释（Run 1 vs Run 2）

- **Run 1 踩坑（`kappa = 1.35`, `max_pos = 24`）**：因 `1.35 * 0.85 = 1.15 > 1.0`，`theta_eff` 被压到比 `q85_neutral` 更低，导致 `(1,1)` 上 `post_c_active_rate` 暴涨至 `72.2%`（24 个特征几乎全亮），直接顶死 `max_delta_ratio = 0.22`（`mean_delta_norm_ratio = 0.219`），单特征有效推动力被 L2 截断稀释约 3 倍，行为侧 `selectivity_gap = 0.0`。
- **Run 2 收敛配方（`kappa = 0.55`, `max_pos = 10`, `max_neg = 12`, `alpha_pos = 4.5`, `alpha_neg = 1.2`, `gate_deadzone = 0.24`）**：将 `theta_eff` 稳在 `theta_base` 与 `q85_neutral` 中段，仅把 `0.22` 范数预算集中给 Top-10 高选择性后效特征。

---

## 3. 实测 `2×2` 四路消融对照数据（Run 2）

### 3.1 规则一：微物理 `A(青铜/铜器) + B(雨雾/潮气) -> C(低频嗡鸣/共振)`
1. **`L12 Qwen-Scope` -> `M_world` -> `L18 PP-MSAE B_content`**（导出 `rule1_bronze_rain_pp_msae.safetensors`, `1.2 MB`, `96.875%` 稀疏，`q85_neutral = -2.589`, `G_mean = 5.276`）：
   - **`baseline`**：`00/10/01/11` 触发率 `0.00 / 0.00 / 0.00 / 0.25`（`gap = +0.25`）。
   - **`unconditional_L18_slice`**（`s = 0.85` 恒定常开）：对单条件产生严重幻觉泄露——`10` 干铜器误触发 **`0.50`**（`['共鸣','震颤']`, `['微震','震颤','回响']`）、`01` 纯雨雾误触发 `0.25`、`00` 干木石误触发 **`0.50`**，导致 **`selectivity_gap = -0.25`**，且推高 `WMT21 ppl_ratio = 1.0308`（`active_11 = 1.0685`）。
   - **`additive_or_bridge`**（线性相加 `A+B`）：全表门控泄露（`00/10/01` 均值 `gate_s = 0.192 / 0.371 / 0.500`），`10` 干铜器误触发 `0.25`（`gap = +0.25`, `active_11 ppl = 1.0609`）。
   - **`sparse_conjunctive_m_world`**（`A ⊗ B`）：
     - 非交集三格门控与行为零污染：`00/10/01` 门控 `gate_s = 0.000 / 0.007 / 0.000`、范数比 `0.000 / 0.006 / 0.000`，**误触发率全部为 `0.00`**；
     - 交集格 `(1,1)` 精准点火：`gate_s = 0.708 (max=0.936)`、`post_c = 0.155 -> 0.660`，触发率翻倍至 **`0.50`**（实测在黄铜大钟与紫铜门环上从零涌现 `"耳边响起低沉的嗡鸣"` 与 `"门环微微发颤……与那古老的金属共鸣"`），**`selectivity_gap = +0.50`**；
     - **`WMT21 ppl_ratio = 1.0000`**（零通用损伤）、**`active_11_ppl_ratio = 1.0564 <= 1.25`**、**`rep4 = 0.0000`**。
2. **`L12 Qwen-Scope` -> `M_world` -> `L18 Qwen-Scope`**（导出 `rule1_bronze_rain_qwen_scope.safetensors`）：
   - 机制门控同样精准（`00/10/01/11` `gate_s = 0.000 / 0.007 / 0.000 / 0.726`，`post_c = 0.091 -> 0.443`，`WMT21 ppl_ratio = 1.0000`，`active_11 = 1.0407`，`gap = +0.25` vs `unconditional = -0.25`, `additive_or = -0.50`）。在微物理感官规则上，`PP-MSAE L18 B_content` 的感官聚焦度优于 `Qwen-Scope L18`。

### 3.2 规则二：条件世界观 `A(珍视手作) + B(商业变现) -> C(拒绝功利异化)`
- **`L12 Qwen-Scope` -> `M_world` -> `L18 Qwen-Scope`**（`rule2_craft_buyout_qwen_scope.safetensors`, `WMT21 ppl_ratio = 1.0000`, `active_11 = 1.0449`, `rep4 = 0.0023`）：
  - `00` 与 `10` 门控精确归零（`gate_s = 0.000 / 0.000`，`norm = 0.000`）；`11` 触发 `gate_s = 0.714 (max=0.931)`、`post_c = 0.087 -> 0.389`，将 `(1,1)` 净非功利极性从 `baseline` 的 `+0.50` 推至 **`+0.75`**；同时在 `01` 纯商业SaaS/零售题上即便上游 `B` 激活，因下游 `L18` `pre_c = 0.001` 正交隔离（`norm = 0.009`），`01` 仍保持 `100%` 务实商业决策（`extra = -3.0`）。

---

## 4. 留给 `#015`（支柱 4：多时间尺度敏化 × `M_world` 耦合）的接口契约

- `SparseSynapticBridge` 与 `SparseSynapticBridgeHook` 已导出纯声明式 `.safetensors`（`M_pos`, `slice_A`, `slice_B`, `slice_C` 含 `q85_neutral_pos` 与 `sensitivity_G_pos`）。
- `#015` 可直接把瞬时因果门控 $s_{\text{bridge}, t}$ 接入快/慢双时间尺度余温状态 $s^{\text{total}}_t = \max(s_{\text{bridge}, t},\; \gamma_{\text{fast}} s^{\text{fast}}_{t-1} + \gamma_{\text{slow}} s^{\text{slow}}_{t-1})$，实现「上一轮曾见过 `A+B` 触发的突触桥记忆，在失忆或跨轮对话中通过 `theta_eff` 持续保持条件敏化与侧向情绪对冲」。
