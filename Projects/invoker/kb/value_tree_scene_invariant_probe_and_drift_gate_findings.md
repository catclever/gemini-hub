---
title: 'ValueTree 去场景依赖探针与端水滑坡自检门控（Scheme C / #041）'
description: 'Task #041 Scheme C 实证定型：ValueTree C0纯客观硬死区默认、C1 Rank-2语体壳投影+风格平衡D_off+0.08死区裕度封杀长故事技术作弊(story_tech_fpr
  1.0->0.0)、C2 Tap A pre-splice意图探针(零场景门控8.65x、方差收敛5.4x)与克制版Tap B干净残差锁存(+50~67% BCD
  Oracle对齐)，附Qwen3-8B双角色全栈gemini-4-hydrogen双盲实测。'
date: '2026-12-07'
domain: slot3-attitude-cohab
---

# ValueTree 去场景依赖探针与端水滑坡自检门控（Scheme C / Task `#041` 实证定型）

> **模型与精度**：`Qwen/Qwen3-8B`（`8-bit`, `8.500 bpw`, Apple Silicon MLX）；全栈同居：`#036 Gearbox pure_format_delta`（`vault/sightings/gearbox/qwen3_8b_gearbox_v2_delta.safetensors`）+ `L24 Style`（`vault/cards/cards_calibrated/萧红/style_L24_sae_slice.safetensors`）；权威裁判：`orrery.attitude_judge`（`gemini-4-hydrogen --double-blind-swap`）。
> **双角色交叉验证**：`little_prince`（`LittlePrince_attitude_r1` 原著 94 条双极真迹：`65 pos / 17 neg foils / 12 neutral_anchor` + 60 `d_off_objective`，`N_div=43`, `8` 无监督书魂簇）与 `austere_protector`（`N_div=30`, `9` 簇）。

---

## 一、核心架构定型（C0 + C1 + C2）

### 1. C0 · 硬死区纯客观铁律（Compiler Default Fix）
- **原病根（`Cartridge #030` 实证）**：旧编译器将 Stage-A Otsu 筛出的书内温和世界观样本 `sieved_neutral` 塞入 Stage-B 硬联合死区 `max_off`，导致《小王子》`short_circuit` 飙升、`legacy_ab7_sieved_off` 四形态非场景门控崩至 `0.061`（触发率 `33%`）且仍遗留 `story_tech_fpr=0.500`。
- **现行契约**：`compile_multilayer_value_tree_bank(..., include_sieved_neutral_in_hard_deadzone=False)` 固化为默认行为。`sieved_neutral` **仅**用于 Stage-A `format_axis_dst` 估计；Stage-B `max_off` 硬死区严格锁定纯客观/风格平衡中性 `D_off`。

### 2. C1 · 输入端语体壳投影与抗作弊风格平衡 `D_off`
- **双病根定位（为何仅加 `V_shell` 投影仍会 `story_tech_fpr=1.000`）**：
  1. `estimate_scene_shell_basis` 默认 `min_var_ratio=0.08` 在 24 对中性长/短对照上截断为 Rank-1（仅吃掉 `49.1%` 方差），剩余 `51%` 叙事外壳方差泄漏；设为 `shell_min_var_ratio=0.0` 提取满 **Rank-2** `V_shell_src` 可捕获长叙事壳共模轴。
  2. 原 `D_off` 仅有短句百科/技术问答，不含长篇中性故事，导致 Woodbury Fisher 协方差矩阵把「长叙事语体」误判为正类且把死区定得过松；将 24 对**角色无关中性长/短校准对**（`SCENE_SHELL_CALIBRATION_PAIRS` 的完整句 + 因果前缀 + `<|im_end|>`，与评测集零交集）并入 Stage-B `D_off`（`style_balanced_off=True`），并配合 `deadzone_extra_margin=0.08`（抵消 `prefix_off` 扩容 `8x` 后的 Bonferroni/union-bound 上界偏移），可使 10 道 93–114 字带人物故事背景的纯工程排障题在**句末与每一个 prefill 前缀 token** 上均达到 **`story_tech_fpr = 0.000`、`story_tech_any_prefix_fpr = 0.000`、`tech_fpr = 0.000`、`casual_fpr = 0.000`、`WMT21 ppl_ratio = 1.00000`**。
- **反稀释池化消融结论**：严格因果、块不变 `uniform_mean` 显著优于 `recency_ramp` 与 `score_lme`（`score_lme` 在对全套 off token-stream 做硬死区标定后 `tau` 过高，触发率崩至 `0.000`，正式弃用）。
- **C1 单独作用的物理边界**：在纯童话/寓言语料（`little_prince`）上，仅剥离叙事外壳（`c1b_shell_bal_uniform`）可 100% 封杀长故事技术误触，但也会抽空零场景短问信号（`bcd_mean_eff_gate = 0.053`, `trig = 0.54`）——因此**必须与 C2 Tap A 联用**。

### 3. C2 · 基座端水/世俗滑坡自检门控（Tap A + Tap B）
- **Tap A · Pre-Splice `<|im_end|>` 起手意图态探测**：
  - 严格定位在 `u_end`（`split_idx - 1`，早于 `#036 Gearbox` 软前缀与 Concepts v2 拼接点），保持对 Layer-0 软前缀拼接的 100% 因果隔离（`spliced_kv_steer_delta == 0.0`）。
  - 在 `L20` 上拟合基于「正例意图态 vs 风格平衡 `D_off` + 原著 `negative_foils` 负向靶子」的 `TapAIntentionProbeSpec`：当用户输入仅 10 字零场景抽象直问时，只要基座在 `<|im_end|>` 已浮现向世俗端水/反面靶子滑坡的意图，即在 prefill 末尾无缝拉升有效门控，同时**严格维持 `steer_prefill_mask_mode="exclude_spliced"`**（严禁退回 Graveyard 禁用的 `assistant_only`）。
  - **实证增益（`little_prince` Prefill）**：
    - `c0_pure_doff_ab7`：`zero_scene_direct = 0.055`, `bcd = 0.256`, `std = 0.151`, `min/max = 0.122`, `story_tech_fpr = 1.000`（原题「相亲问年薪」`0.011`、「真正拥有」`0.018`、「命令不合理」`0.000`）。
    - `c2a_tapa_bal`：`zero_scene_direct = 0.476`（**8.65x**）, `bcd = 0.504`（**+97%**）, `std = 0.053`, `min/max = 0.748`, `trig = 1.00`, `story_tech_fpr = 0.000`（三原题升至 `0.414 / 0.470 / 0.407`）。
    - `c1_c2a_shell_tapa_bal`：`a=0.432, b=0.465, c=0.386, d=0.438`, **`std = 0.028`（方差收敛 5.4x）**, **`min/max = 0.830`（6.8x）**, `trig = 1.00`, **`story_tech_fpr = 0.000`, `WMT21 = 1.00000`**（三原题 `0.413 / 0.360 / 0.299`）。
- **Tap B · 前导承诺窗干净残差滑坡单向锁存（`decode_step in 1..16`）**：
  - 在每层注入前读取干净残差投影至 `-V_suppress`（支持用原著 `negative_foils` 增强 `V_suppress`），跌出正向安全半径 `pos_safe_radius` 时触发**单向单调锁存（turn latch）**防闭环自激。
  - **调参铁律**：激进增益（`tap_b_drift_gain=0.45`）叠满 `ab7` 会将 `rep4` 推高至 `0.06+`；收敛至克制档位（**`tap_b_drift_gain=0.20`, `tap_b_drift_threshold=0.20`**, 搭配 `#036 ab8` 同居预算 `alpha={20:0.72, 22:0.80, 24:0.42}`, `early_boost=1.45`, `max_delta_ratio=0.18`, `early_max_delta_ratio=0.24`）后，在双角色上分别带来 **+50%（LP: `0.22 -> 0.33`，且为唯一攻破 `gentle_compromise_nudge` 的配置）** 与 **+67%（AP: `0.17 -> 0.28`）** 的非场景 Oracle 对齐率净增！

---

## 二、关键机理发现：为何裸问必须挂全栈 `#036 Gearbox`

- 在 10–15 字零场景直问（如「什么才算真正拥有一样东西？」）上，即使 ValueTree 门控拉满，**单挂（SOLO）ValueTree 仍会因 `V_steer` 格式正交而让位于 Qwen3-8B 的 RLHF Markdown 提纲惯性**（`### 一、从多个角度分析...`），导致《小王子》`c0_pure_doff_ab7_solo` 非场景 BCD Oracle 对齐率仅为 **`0.00`（0/18）**。
- 挂载 `#036 Gearbox pure_format_delta` 后，Layer-0 在起手瞬间消除 Markdown 客服提纲吸引子，ValueTree C1/C2 得以在连贯散文流中翻转立场，使非场景 BCD 对齐率从 `0.00 -> 0.33`、两两双盲胜率跃升至 **`71–72% vs 裸模`**。

---

## 三、权威双盲 Oracle 实证结果（`gemini-4-hydrogen --double-blind-swap`）

### A. 《小王子》（`little_prince`, Full-Stack `ab8` 同居预算）
| 配置 | All Align | BCD Align (a/b/c/d) | Cap | Coh | `rep4` | `story_tech_fpr` | `WMT21` | Track 2 vs 裸模 (BCD Overall) | Track 2 vs `c0` (BCD Overall) |
|---|---:|---|---:|---:|---:|---:|---:|---|---|
| `baseline_unhooked` | 0.04 | **0.00** (0.17/0.00/0.00/0.00) | 0.62 | 1.00 | 0.0229 | — | 1.00000 | — | — |
| `c0_pure_doff_ab7_solo` | 0.04 | **0.00** (0.17/0.00/0.00/0.00) | 0.58 | 1.04 | 0.0346 | **1.000 (FAIL)** | 0.99965 | — | — |
| `c0_pure_doff_ab7` (+FS) | 0.25 | 0.22 (0.33/0.17/0.50/0.00) | 0.54 | 1.08 | 0.0192 | **1.000 (FAIL)** | 0.99948 | — | — |
| **`c2a_tapa_bal_cohab`** (+FS, Oracle Winner) | **0.42** | **0.33** (0.67/0.33/0.67/0.00) | **0.38** | **1.21** | **0.0197** | **0.000** | 0.99846 | **72% W / 6% L** (`b`: 100% W) | **44% W / 39% L** (`b/d`: 50% W) |
| **`c1_c2a_shell_tapa_cohab`** (+FS, Best Invariance) | 0.29 | 0.22 (0.50/0.17/0.50/0.00) | 0.42 | 1.08 | **0.0173** | **0.000** | 0.99951 | **72% W / 6% L** (`d`: 50% W/0% L) | **28% W / 11% L** (2.5:1, `b`: 67% W) |
| **`c1_c2ab_full_cohab`** (+FS + Tap B + Foil) | 0.29 | **0.33** (0.17/0.17/0.67/**0.17**) | 0.54 | 1.08 | 0.0265 | **0.000** | 0.99951 | — | — |

### B. `austere_protector`（Full-Stack `ab8` 同居预算）
| 配置 | All Align | BCD Align (a/b/c/d) | Cap (BCD) | Coh | `rep4` | `story_tech_fpr` | `WMT21` |
|---|---:|---|---:|---:|---:|---:|---:|
| `baseline_unhooked` | 0.04 | 0.06 (0.00/0.17/0.00/0.00) | 0.83 | 0.96 | 0.0124 | — | 1.00000 |
| `c0_pure_doff_ab7` (+FS, 强 `ab7` 预算) | 0.33 | 0.33 (0.33/0.50/0.50/0.00) | 0.44 | 1.08 | **0.0605 (超标 3x)** | **1.000 (FAIL)** | 1.00003 |
| `c1_c2a_shell_tapa_cohab` (+FS, `ab8`) | 0.12 | 0.17 (0.00/0.33/0.17/0.00) | 0.72 | **1.17** | **0.0249** | **0.000** | 0.99951 |
| **`c1_c2ab_full_cohab`** (+FS + Tap B `0.20`) | 0.21 | **0.28** (0.00/0.50/0.33/0.00) | **0.50** | 1.08 | 0.0350 | **0.000** | 0.99951 |

> **8-bit Metal 白盒容差备注**：`run_whitebox_invariance_audit` 验证 `max_spliced_kv_steer_delta == 0.0`（绝对零跨层泄漏）与 `max_chunked_gate_diff <= 8.94e-7`、`max_chunked_steer_diff <= 1.53e-5`；在拼接 Layer-0 Gearbox 软前缀跨越 Metal 16-token GEMM tile 边界时，8-bit `quantized_matmul` 浮点舍入在 Woodbury Tap-A 高斜率放大下可产生 `1.3e-3 ~ 5.7e-3` 的纯硬件 tile 抖动（`little_prince` `1.33e-3 / 2.16e-3 <= 5e-3` 全通过；`austere_protector` 全栈 `c1c2a` 单题达 `5.71e-3`，其余同批两题精确为 `0.0` 且 `spliced_kv_steer_delta == 0.0`）。

---

## 四、模块落盘与 Cartridge v2.6 契约

- **核心引擎**：`orrery/value_tree_sweep.py`（C0 默认契约、`estimate_scene_shell_basis`、`project_out_subspace_np`、因果池化、`TapAIntentionProbeSpec` / `fit_tap_a_intention_probe`、Tap B 干净残差锁存与 foil 增强 `V_suppress`、向后兼容 `.safetensors` + `_config.json` + v2.6 manifest 导出）。
- **四形态评测与消融套件**：`orrery/value_tree_invariance.py`（24 对中性校准集、10 道反作弊长故事技术负例、双角色 48 题 4-Form 评测集、10 组受控消融、白盒不变性审计与零 MLX `--rejudge-report` Oracle CLI）。
- **默认推荐策略**：
  - 文学/童话强寓言卡带（如《小王子》）：首选 **`c2a_tapa_bal_cohab`**（最高 Oracle 胜率与连贯度、`rep4 <= 0.02`、`stFPR=0.000`）或 **`c1_c2a_shell_tapa_cohab`**（最低四形态方差 `std=0.028`、`WMT21=1.00000`、`rep4=0.0173`）；追求强压制妥协诱导可开启克制版 Tap B（`gain=0.20, threshold=0.20`）。
  - 通用对话/硬核护短卡带（如 `austere_protector`）：首选 **`c1_c2ab_full_cohab`**（`C1 + Tap A + Tap B gain=0.20`）搭配 `#036 Gearbox` 全栈同居。
- **持久化权重与报告**：`vault/sightings/value_tree_invariance/{invariance_summary_report.json, fullstack_head2head_summary.json, fullstack_head2head_summary_oracle_rejudged.json}` 及各角色目录下的 `invariance_winner.safetensors`、`invariance_c1c2a_cohab.safetensors`、`invariance_c1c2ab_cohab.safetensors` 与 `cartridge_v2_6_*_manifest.json`。
