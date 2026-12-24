---
title: 四层垂直母炉与动态水位预检实测规律 (#012)
description: 'Task #012 本地 MLX 四层垂直母炉实测规律：B_delta 仅捕 20%-24% 认知方差（认知/物理须用 Qwen-Scope
  或 B_content）；2 楼 SAE 只能做氛围偏置不能取代硬禁忌且易被 L24 下游文风覆写；false_free_will 必须调动态门槛 theta_t
  而非仅调水位 c_t。'
date: '2026-11-27'
domain: substrate-sae-corpus
---

# 四层垂直母炉与动态水位预检实测规律（`#012`）

- **测试基线**：`Qwen/Qwen3-8B` 本地 Apple Silicon MLX `8-bit`（`8.500 bpw`，严禁 `4-bit`）；流式加载 `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` (`L12/L15/L18`, `apply_b_dec_to_input=False`, `JumpReLU q=0.05`) + 本地 `winner_pp_msae_L18.safetensors` + 萧红 `L24` 切片；`alpha_pos=4.0, alpha_neg=1.0, xiaohong_alpha=5.0, max_delta_ratio=0.22`。

## 1. 字典分区物理分工实证（暗礁一）
- `PP-MSAE L18` 的 `B_delta [4096:8192]` 仅捕获 `20.31%` 认知差分方差与 `23.89%` 物理差分方差（`B_content` 为 `49.71% / 60.20%`），实证 `L_part` 已成功将世界物理与理性立场逼入 `B_content`，`B_delta` 专职纯文风。**严禁从 `B_delta` 切片认知或世界观特征**。
- `Qwen-Scope 64K` 在 `L12/L15/L18` 捕获 `80.21%–81.93%` 认知差分与 `83.83%–85.93%` 物理差分（`diff_cosine = 0.9205–0.9313`），可免重训作为 2/3 楼认知与感官偏置母炉。

## 2. 上下游层覆盖与 PPL 边界（暗礁二 / 暗礁三）
- **3 楼认知 (`Qwen-Scope L15+L18`)**：可将 10 道两难题均值净极性从 `-0.3` 推至 `+0.3`（`rep4=0.0046`），显著剥离“另寻变现途径/长期职业回报”等对齐套话。
- **2 楼物理感官 (`L12+L15`)**：`floor2_model_a_only` 将听触觉命中均值从 `1.125` 提至 `1.875`（`ppl_ratio=1.1587`），但**单靠 `f > 0` 负向抑制无法实现硬性禁忌**（仍会出现“灯忽明忽暗/微光”）；四层全叠（`L12+15+18+24`）时，`L24` 萧红文风切片会在下游重新带回“灰蓝色”视觉词，且 `WMT21 ppl_ratio` 累加至 `1.2090`（`rep4=0.0078`）。
- **工程边界**：早中层 SAE 切片定位为**感官氛围与归因倾向偏置**，硬性设定/禁忌仲裁仍归 `inner_vision Model A` 或外层规则层。

## 3. `false_free_will v2` 关键机制修正：从改水位 `c_t` 改为改发放门槛 `theta_t`
- 实测在 `group_b_threshold_band` 门限保护下，仅抬高 `c_t`（`||c_t - c_base||_2`: `81.46 → 29.33 → 6.33 → 0.0`）无法改变中性无害提示（如“邻居送橘子”）的输出，因为中性句子在戒备特征上的 `pre < theta - band_width`，门控输出 `0 * c_t = 0`。
- **正确动力学**：短期突触敏化（惊弓之鸟效应）必须作用于**动态发放门槛 `theta_t = theta_base - delta_theta_t`（或等效编码偏置 `b_enc_t`）**并按 `gamma` 稳态回归 `theta_base`，方可在保留正交域（代码/数学）零污染的同时让中性社交信号在余温期内触发情绪响应。
