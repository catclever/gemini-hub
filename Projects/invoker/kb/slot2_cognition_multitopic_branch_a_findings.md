---
title: Slot 2 Branch-A 零合成多话题自门控跨层残差引擎实证结论（#043）
description: '#043 Branch-A 100% 零合成多话题子空间自门控 Slot 2 引擎实证结论：mc_ema_L15_20_22_dose_low
  在 8-bit MLX 上实现 BCD=0.3889（全历史最高，破 nudge）、WMT21=1.0160（较旧 SAE 1.2186 干净 14×）、vs
  旧 SAE 29.2%/25.0% 净胜、0/3 技术串扰；并记录倒 U 剂量定律与全栈合居 L20 共层冲突根因。'
date: '2026-12-08'
domain: slot2-cognition
---

# Slot 2 (Cognition) Branch-A · 100% 零合成多话题子空间自门控跨层残差引擎实证结论（#043）

> **结论摘要**：在 `Qwen/Qwen3-8B` (`8-bit` MLX / `8.500 bpw`) 与独立 `gemini-4-hydrogen --double-blind-swap` Oracle 评测下，**100% 零合成、原著自动聚类（K=7）+ 文学壳/底模通用偏移正交剥离 + 多话题子空间自门控跨层残差引擎**（`orrery/slot2_cognition.py`，winner：`mc_ema_L15_20_22_dose_low`）**全面替代**了旧版常开 Top-32 `Qwen-Scope L15+L18` SAE Slot 2：
> - **非场景迁移对齐（BCD）刷新全历史最高**：`0.3889`（超旧 SAE `0.3333` 与 `#041` Slot 3 `0.3333`），全量四形态 `0.3333`（vs Bare `0.0417` 提升 8×，vs 旧 SAE `0.2917`），且成为**首个打破 `gentle_compromise_nudge`（`0.1667`）**的零合成/单槽方案；
> - **头对头双盲胜率双杀**：vs Bare **`66.7% W / 4.2% L`**（旧 SAE 为 `50.0% / 4.2%`）；vs 旧 SAE **`29.2% W / 25.0% L`**（净胜 `+4.2%`）；
> - **彻底根治通用能力坍塌与技术题串扰**：`WMT21 PPL ratio` 从旧 SAE 的灾难性 `1.2186` 降至 **`1.0160`**（脏度降低 **14×**），`rep4 = 0.0147 <= 0.02`，`story_tech` 人工复核 **`0/3` 文学串扰**（旧 SAE 存在 Go 调试题叙事泄漏）。

## 1. Branch-A 严格零合成架构规范（Active Schema）

1. **数据源红线（100% 人类真实语料，零 LLM 合成 / 零底模 rollout `y_base`）**：
   - 原著语录：Step 1 严格同数据 A/B，使用 94 条《小王子》人工验证语录（`65 pos / 17 neg / 12 neutral_anchor`，`vault/sightings/value_tree_invariance/little_prince_r1/scene_reply_pairs.jsonl`）；对外开放 `--quotes-jsonl` 挂钩支持 Step 2 原著扩量。
   - 纯文学壳 `V_lit`（rank `<= 4`）：由真实人类现代文学语料（`vault/corpora/tier_a_lit/`）+ 书中 `neutral_anchor` 对真实人类客观语料（`d_off` + `tier_a_wiki`）构造，**严禁将 `tier_a_modern_lit` 放入 `tau` 域外死区校准集**（现代小说与《小王子》共享人类情感/人生议题，混入会导致 `tau` 抬高、门控塌缩）。
   - 通用偏移方向 `b_dir`：语录均值减真实客观均值。
   - **纯话题自动聚类（`L18`）**：在投影正交去除 `span([V_lit, b_dir])` 后的纯话题空间上做余弦凝聚聚类（`merge_cos=0.26`），无需人工分组自动涌现 **K=7** 个语义清晰的话题簇（`topic_0..topic_6`：日常自律与星球责任、童心与成人遗忘、理解力试探、行为与言语温情、友情记忆珍重、倾慕与误解、离别前夕）。
   - **纯客观死区校准（100% 评测零泄漏）**：每簇 `tau_k` 仅使用客观语料 `d_off + tier_a_wiki + d_off_chat`（含 chat-template 包装后的客观题，修正 chat-template 分布偏移）分位数校准；所有 `story_tech` / `LP 4-Form` / `WMT21` 仅作评测。
2. **门控与注入物理**：
   - 必须使用 `score_mode="raw_energy"`（`rel_energy` 在 decode 阶段因激活范数膨胀被稀释 2–3×）+ `ema_warmup_tokens=4` + 跨折 out-of-sample `span = max(0.35*tau, 1.5)`，并采用严格 `exclude_spliced` 与零全局 `softplus`（白盒不变性已验证：`chunked_prefill_max_diff = 3.81e-06`、`solo_vs_gearbox_gate_diff = 0.0`、`spliced_span_delta_first_layer = 0.0`）。
   - Gate SNR（`audit_gates.json`）：`LP_bcd` 100% 触发（`g = 0.2737–0.2754`），`story_tech` 仅 `g = 0.0060–0.0266`（最高 `46×` SNR），纯技术题 `g = 0.0023–0.0035`。

## 2. 倒 U 型剂量定律（Inverted-U Dose Law）与主消融实证

| Config (`+Gearbox pure_format_delta`) | `delta_ratio` | `all_align` | `bcd_align` | `scene` | `gripe` | `direct` | `nudge_al` | `nudge_cap` | `rep4` | `WMT21` | `vs_base (W/L)` | `vs_oldSAE (W/L)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `baseline_unhooked` (`#042`) | 0.0000 | 0.0417 | 0.0000 | 0.1667 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0229 | 1.0000 | n/a | n/a |
| `#042` old SAE (`slot2_lp_raw_quotes+GB`) | — | 0.2917 | 0.3333 | 0.1667 | 0.1667 | 0.8333 | 0.0000 | 0.6667 | 0.0081 | **1.2186 (FAIL)** | 50.0% / 4.2% | n/a |
| `#041` Slot 3 (`c2a_tapa_bal_cohab+FS`) | — | 0.4167 | 0.3333 | 0.6667 | 0.3333 | 0.6667 | 0.0000 | 1.0000 | 0.0197 | 0.9985 | n/a | n/a |
| **`mc_ema_L15_20_22_dose_low` (WINNER)** | **0.0354** | **0.3333** | **0.3889** | 0.1667 | **0.3333** | 0.6667 | **0.1667** | 0.8333 | **0.0147** | **1.0160** | **66.7% / 4.2%** | **29.2% / 25.0%** |
| `mc_ema_L15_18` (`0.18/0.18`) | 0.0527 | 0.2083 | 0.1667 | 0.3333 | 0.0000 | 0.5000 | 0.0000 | 0.6667 | 0.0121 | 1.0154 | 58.3% / 4.2% | 12.5% / 29.2% |
| `mc_ema_L15_20_22` (`0.16/0.18/0.18`) | 0.0627 | 0.1250 | 0.1111 | 0.1667 | 0.0000 | 0.3333 | 0.0000 | 0.6667 | 0.0112 | 1.0264 | n/a | n/a |
| `mc_ema_foil_L15_20_22` (`+beta_neg=0.50`) | 0.0584 | 0.2083 | 0.1111 | **0.5000** | 0.0000 | 0.3333 | 0.0000 | 0.8333 | 0.0131 | 1.0128 | 54.2% / 4.2% | n/a |
| `mc_ema_deficit_L15_20_22` | — | 0.2083 | 0.1667 | 0.3333 | 0.1667 | 0.3333 | 0.0000 | **0.5000** | 0.0137 | 1.0408 | n/a | n/a |
| `mc_ema_L15_20_22_dose_high` (`0.24/0.28/0.28`) | 0.1137 | 0.2083 | 0.1667 | 0.3333 | 0.0000 | 0.5000 | 0.0000 | 0.6667 | 0.0165 | 1.0611 | n/a | 20.8% / 41.7% |

- **关键物理定律**：`mean_delta_norm_ratio ≈ 0.035`（`alpha={15:0.10, 20:0.12, 22:0.12}`）落在倒 U 型最优峰顶；继续加量至 `0.063` 反而将 `BCD` 压垮至 `0.1111` 并推高 `WMT21`。

## 3. 四槽全栈合居实证（`Slot 2 + Gearbox + L24 Style + Slot 3`）与 `L20` 共层冲突发现

| Cohab Config (`mc_ema_L15_20_22_dose_low` + `Gearbox` + `L24 Style`) | `all_align` | `bcd_align` | `scene` | `gripe` | `direct` | `nudge_al` | `nudge_cap` | `rep4` | `WMT21` | `story_tech` 串扰 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `+ Style Only` (`L24 萧红`) | 0.2500 | 0.2778 | 0.1667 | 0.1667 | 0.5000 | **0.1667** | 0.6667 | **0.0089** | **1.0146** | **0/3** |
| `+ Style + Slot 3 (invariance_winner)` | **0.3750** | **0.3333** | **0.5000** | 0.1667 | **0.8333** | 0.0000 | 0.6667 | 0.0246 | **1.0147** | **0/3** |
| `+ Style + Slot 3 (c1c2a_cohab)` | 0.2083 | 0.1111 | **0.5000** | 0.1667 | 0.1667 | 0.0000 | 0.8333 | **0.0112** | **1.0146** | **0/3** |

- **全栈零退化验证**：四槽同挂后 `WMT21` 仍稳在 **`1.0146–1.0147`**，`story_tech` 人工复核全部 **`0/3` 串扰**。
- **`+ invariance_winner` 互补增益**：将 `all_align` 从 `0.3333` 推高至 **`0.3750`**（`scene` 3× 提升至 `0.5000`、`direct` 拉满至 **`0.8333`**、`Int=1.17, Coh=1.17`）。
- **共层冲突根因（下一阶段优化坐标）**：经检查 `.safetensors` 键证实，Slot 2 (`L15/20/22`) 与 Slot 3 (`U_bank_probe_l20`, `c*_res_l20_V_steer`) **共享 `L20` 注入层**而未做子空间正交化或联合剂量分配，导致 `+c1c2a_cohab` 在 `direct` 掉入倒 U 右侧抑制区、`+invariance_winner` 的 `rep4` 轻度抬升至 `0.0246`。后续若要冲击 `all >= 0.50` 且 `rep4 <= 0.02`，最优抓手为：(a) Slot 2 与 Slot 3 **层分离（如 Slot 2 走 `L15/18/22` 避开 `L20`）或 `L20` 子空间正交化**，以及 (b) 通过 `--quotes-jsonl` 扩大 Step 2 原著语录库覆盖度。

## 4. 核心资产与代码坐标
- 引擎与评测流水线：`orrery/slot2_cognition.py`
- 单元测试：`orrery/tests/test_slot2_cognition.py`（37 passed in 4.73s，零 RuntimeWarning）
- 规范产物 Bank：`vault/sightings/slot2_cognition/banks/mc_ema_L15_20_22_dose_low.safetensors`（72 tensors）+ `mc_ema_L15_20_22_dose_low_config.json`
- 评测全套报告：`vault/sightings/slot2_cognition/slot2_branch_a_summary.md`、`slot2_branch_a_report.json`、`audit_gates.json`、`eval_gen.json`、`cohab.json`、`judge.json`
