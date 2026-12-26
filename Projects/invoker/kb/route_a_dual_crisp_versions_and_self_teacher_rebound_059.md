---
title: Route A 双版本 0p_crisp 留存规范与 L0 自教师长度-暖壳回流相变律（#059）
description: 保留并自解释命名双版本 Route A 机身滤镜（qwen3_8b_clutch_0p_crisp_terse_t84 与 qwen3_8b_clutch_0p_crisp_balanced_t144），实证揭示
  Qwen3-8B 自教师放宽至 144 tokens 时的暖男回流相变律（warm 1.08->1.83，全栈小王子盲辨 58%->8%）及两版分工。
date: '2026-12-26'
domain: gearbox-alidade
---

# Route A 双版本 `0p_crisp` 留存规范与 `L0` 自教师长度-暖壳回流相变律（`#059`）

> **清单索引**：`vault/sightings/early_voice_059/crisp_presets_manifest.json`  
> **CLI 入口**：`python -m orrery.early_voice train-route-a --crisp-profile {terse_t84,balanced_t144}`

## 1. 两版并存文件与直接对照（`Qwen/Qwen3-8B` 8-bit MLX + L1 `lan_deepseek`）

| 机身滤镜（`gearbox_v2_clutch`） | 文件路径 | `t_max / kl_win` | `zero_frac` | 单挂 `AD_len / chars / rep4` | 单挂盲评 `warm↓ / coh↑` | 叠全栈小王子 `warm↓ / LP% / rep4` | 叠全栈鲁迅 `warm↓ / NH% / rep4` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `0p_format`（旧基准） | `vault/sightings/gearbox/presets/qwen3_8b_clutch_0p_format.safetensors` | — | `68.4%` | `39.7 / 387.6 / 0.0265` | `1.92 / 1.67` | `1.92 / 0% / 0.0242` | *(Cartridge `#053` 暖男同化)* |
| **`0p_crisp_terse_t84`**（极简强破壳版） | `vault/sightings/early_voice_059/qwen3_8b_clutch_0p_crisp_terse_t84.safetensors` | `84 / 64` | `58.9%` | **`16.4 / 90.2 / 0.0042`** | **`1.08 / 1.92`** | **`0.17 / 58% / 0.0035`** 🏆 | **`0.42 / 33% / 0.0000`** 🏆 |
| **`0p_crisp_balanced_t144`**（自然展开中短句版） | `vault/sightings/early_voice_059/qwen3_8b_clutch_0p_crisp_balanced_t144.safetensors` | `144 / 96` | **`80.7%`** | **`27.4 / 260.6 / 0.0156`** | `1.83 / 1.83` | `1.58 / 8% / 0.1047` | `1.33 / 8% / 0.0415` |

## 2. 机理发现：L0 自教师长度-暖壳回流相变律
- 用 `Qwen/Qwen3-8B` 自身充当教师蒸馏 `L0` 去壳离合器时，即便系统提示词明令禁止温情安慰，当教师生成预算放宽到 `144 tokens` 时，基座仍会在第 2–3 句之后自然滑回 RLHF 心理博主安慰吸引子（如 *“生活不是一直要轰轰烈烈，有时候，一个烤红薯的温度，也能照亮一段路”*），且 `clean_delta_zero_fraction` 升至 `80.7%` 令 `L0` 破壳力变轻。
- **使用分工**：
  - **需要真正“换卡即换魂” / 强脱暖男壳 / `#051` 极简白描** -> 选用 **`0p_crisp_terse_t84`**；
  - **仅需把 `0p_format` 的 `39.7` 字超长句温和压回 `27.4` 字自然展开、零短题截断（`mean_chars=260.6`）** -> 选用 **`0p_crisp_balanced_t144`**；
  - 若未来需“既自然长展开、又强脱暖男壳”的 v3 离合器，不可依赖 `Qwen3-8B` 自生成 144-tok 教师文本，须改用人工中性真迹或去温情外源平实语料蒸馏。
