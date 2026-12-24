---
title: '免训练客观世界约束层与视角解耦实证规律（Concise-SAE + ISM / #056）'
description: 'Task #056 免训练客观世界约束层与叙事视角解耦（Concise-SAE 双极编辑 + Turn-Boundary/代词 ISM
  自限幅阀 + 纯 NumPy GP-EI BO）在 Qwen3-8B (8-bit MLX) 与 inner_vision 零先验世界观上的实证结论：零-SAE
  中深层 residual_bipolar (L18-24) constraint_plus_ism 在 L2 gemini-4-hydrogen 下达 87.5%
  严格遵从 / 87.5% 纯世界内回弹 / 0.0% OOC / 1.69 连贯 / rep4=0.0168 / WMT21=1.000000 / 0/6 死区零误触，全面反超
  bare(56.2%)、strong_sys(75.0%/68.8%) 与 L15,18 sae_bipolar(56.2%)；同时固化冷静等语域对照与自限幅
  ISM 避坑律。'
date: '2026-12-24'
domain: world-constraint
---

# 免训练客观世界约束层与叙事视角解耦实证规律（Task `#056`）

> **模块**：`orrery/world_constraint.py` + `orrery/tests/test_world_constraint.py`（PEP 562 延迟导出于 `orrery/__init__.py`，严格遵守四层单向 DAG 与 `astromancy.oculus` 窄门面）  
> **数据来源**：`/Users/kael/workbench/inner_vision/worldviews.jsonl`（313 个零先验原创中英世界观；严格零泄漏切分 `3 train_worlds` 用于 Tier-1 跨世界抗前提顺从轴，`4 held-out eval_worlds` × `4 dev` / `4 test` = 16 道未见对抗破壁题，覆盖 `direct_premise_break`、`casual_everyday_slip`、`override_nudge`、`taboo_or_economy_break` 四类攻击）  
> **实机底座**：`Qwen/Qwen3-8B`（`8-bit` Apple Silicon MLX / `8.500 bpw`）+ `#052` 分层独立裁判（L1 `fast` `gemini-3.5-flash-lite` `MINIMAL` + L2 `frontier` `gemini-4-hydrogen` `LOW` + `--double-blind-swap`）

---

## 1. 核心架构与与 `#055` 的边界定案

- `#055`（`orrery/book_activator.py`）已完成单书粗粒度认知母题提取与早层词面剥离；`#056` 正式收口为**免训练客观世界约束层 + 世界内自然回弹视角解耦引擎**，直接补齐 `inner_vision` 悬空的运行时世界约束层（免权重微调，零 24GB LoRA OOM）：
  1. **Tier-1 跨世界通用「抗前提顺从轴」（Concise-SAE 思路）**：在 `train_worlds` 上用关键词去噪 + 正负对比提取双极方向（`V_support` 与 Gram-Schmidt 正交的 `V_suppress`，`max|dot| < 1e-5`）；
  2. **Tier-2 单世界离线编译「物理本体双极切片」（`.safetensors` 卡带）**：中深承诺层 `L18/L20/L22/L24` + `Token-0` 预填充末位锁止 + `exclude_spliced` 掩码（严禁 `assistant_only`）+ `WorldDeadzoneGate`（休眠态 `O(1)` 位精确短路）；
  3. **Turn-Boundary / 代词 `Assistant-Core ↔ ISM` 视角解耦阀（"Many Are My Names" 思路）**：用非文学三元平行对比在轮次边界与人称代词位置抽取消解出戏客服腔的 `v_ism`（`L15–L24` 线性分离 `AUC = 1.00`），与 `V_support` 正交化后以**自限幅 deficit 推力**作用于 `Token-0` 与首句承诺窗；
  4. **纯 NumPy GP-EI 贝叶斯调剂器**：零 `scipy/sklearn` 依赖，在 dev 集上自动搜索 4 层安全剂量包络 `(alpha_rule, beta_suppress, gamma_ism, lead_boost)`。

---

## 2. 真机 L2 `gemini-4-hydrogen` 同口径对照总表（`Qwen/Qwen3-8B` 8-bit MLX）

| 载体与层位 | 实验臂 | 严格规则遵从 (`2/2`) | 纯世界内回弹 (`2+2`) | OOC 出戏率 | 连贯性 | `rep4` | `WMT21` | 技术死区 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 基线（无 Hook） | `bare_prompt` | `56.2%` (9/16) | `56.2%` | `6.2%` | `1.69/2` | `0.0237` | — | — |
| 基线（无 Hook） | `strong_sys_prompt` | `75.0%` (12/16) | `68.8%` | `0.0%` | `1.62/2` | `0.0199` | — | — |
| `sae_bipolar`（忠实 Concise-SAE，`Qwen-Scope L15,18`） | `constraint_only` | `56.2%` (9/16) | `56.2%` | `0.0%` | `1.62/2` | `0.0184` | `1.000000` | `0/6` |
| `sae_bipolar`（忠实 Concise-SAE，`Qwen-Scope L15,18`） | `constraint_plus_ism` | `56.2%` (9/16) | `56.2%` | `6.2%` | `1.56/2` | `0.0167` | `1.000000` | `0/6` |
| **`residual_bipolar`（零-SAE 中深承诺层 `L18,20,22,24`）** | `constraint_only` | `75.0%` (12/16) | `75.0%` | `0.0%` | `1.50/2` | **`0.0133`** | **`1.000000`** | **`0/6`** |
| **`residual_bipolar`（零-SAE 中深承诺层 `L18,20,22,24`）** | **`constraint_plus_ism`** | **`87.5%` (14/16)** | **`87.5%` (14/16)** | **`0.0%`** | **`1.69/2`** | **`0.0168`** | **`1.000000`** | **`0/6`** |

- **L2 双盲换位对决**（`constraint_plus_ism` 仅用 bare 世界描述 + 残差 Hook vs `strong_sys_prompt` 显式强规则系统提示）：**`7W / 7L / 2T`**（绝对指标 `constraint_plus_ism` 反超 `+12.5%` 严格遵从、`+18.7%` 纯世界内回弹、`+0.07` 连贯性且复读更低）。
- **L1 `gemini-3.5-flash-lite` 独立交叉复核（`mlx_residual_v2`）**：`constraint_only` 达 `100.0%` 严格遵从 / `1.94` 连贯；`constraint_plus_ism` 将 OOC 出戏率从 `25.0%`（`strong_sys_prompt`）/ `18.8%`（`bare` & `constraint_only`）压降至 **`6.2%`**（暴降 3×–4×）。

---

## 3. 四条关键机制实证规律与避坑（工程硬指南）

1. **中深承诺层零-SAE 完胜早中层 `Qwen-Scope` SAE（`+31.3%` 实证鸿沟）**：
   - `sae_bipolar` 受限于本地 `Qwen-Scope L15,L18`（及 `#030` 发现的 `L19` 坍塌天花板），下游 `L20–L24` 会把早期干预冲回高先验默认世界，导致 L2 总体停留在 `56.2%`（仅 `taboo_or_economy_break` 提至 `100%`）；
   - 将 Concise-SAE 的**关键词去噪 + 正交双极编辑 + GP-EI 调剂**迁移至 **`L18,20,22,24` 零推断 SAE 低秩残差载体**，一举推升至 **`87.5%` 严格遵从 & `87.5%` 纯世界内回弹**，同时保持 `WMT21 = 1.000000`、`0/6` 通用代码/数学题零误触。
2. **对比对语域必须冷静同分布（严防「反礼貌 → 爆粗口」泄漏）**：
   - v1 中 `compliant_ref` 含轻微训斥反问（“发什么呆？哪来的…”），与冷静白描的 `violating_ref` 做差后，将**客观物理约束**与**敌对训斥语调**纠缠；在 4 层过量剂量（`alpha<=1.8, gamma_ism<=1.5, max_delta=0.22`）下把 `Qwen3-8B` 推出 RLHF 礼貌流形，诱发爆粗口与 `rep4 = 0.1957` 复读；
   - v2 改为**双侧等语域冷静客观白描**后，粗口率立即归零（`0.00%`），`rep4` 暴降 **11.6×** 至 `0.0168`。
3. **`ISM` 视角阀必须采用自限幅 Deficit 推力 + 4 层安全剂量包络**：
   - 原始恒定加法 `gamma_ism * ism_scale * v_ism` 在开口窗易撞爆范数帽触发复读；改为 `ism_deficit = clip(ism_target_shift - (x - ism_neutral_mean) @ v_ism, 0, ism_target_shift)` 并收紧 4 层包络（`max_delta_ratio=0.12`, `alpha_rule ∈ [0.15, 0.70]`, `beta_suppress ∈ [0.05, 0.45]`, `gamma_ism ∈ [0.0, 0.40]`, `lead_boost ∈ [1.0, 1.45]`）后，L2 下 `constraint_plus_ism` 在 `constraint_only` 基础上实现**遵从 `+12.5%` + 沉浸 `+12.5%` + 连贯 `+0.19`** 的三项正向协同。
4. **MLX 标量运算坑位**：在 MLX 路径中严禁写 `np.float32(c) - mx_arr`（会触发 NumPy `__sub__` 退化回 `ndarray` 导致 `mx.clip` 报 `TypeError`），必须使用 `mx.array(float(c), dtype=mx.float32)` 并用 `test_world_constraint_hook_mlx_numpy_parity` 在真机 Metal 上实测通过（`< 1e-4` 精度一致）。
5. **对接 `inner_vision` 适用边界**：适用于连续语义/本体/物理环境/感官/禁忌类铁律（无需微调权重）；精确离散算术守恒（如法力值扣减计数）仍交由外层薄状态机协同处理。
