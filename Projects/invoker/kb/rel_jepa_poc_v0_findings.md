---
title: Relational JEPA SubspaceBank v0/v0.1 PoC Empirical Findings (#004)
description: '#004 Relational JEPA SubspaceBank PoC (Qwen3-1.7B L16) empirical results
  (10/15 official v0.1, 11/15 E1 ablation), Bible single-verse linear ceilings (28.3%/29.5%),
  Style intrinsic-rank Pareto tradeoff, live add_slot 0.0 drift verification, and
  Step 3 non-blocking decision.'
date: '2026-11-25'
domain: substrate-sae-corpus
---

# Relational JEPA `SubspaceBank` v0/v0.1 (`#004`) 实证总结

## 1. 本地 Mac 编码器实测吞吐（Apple Silicon 64GB, MLX 8-bit / PyTorch MPS）
- `Qwen/Qwen3-8B` (`8bit` MLX `L20`, `bs=32`, `d=4096`): `3.9 texts/s` on 206-char slice (~167m for 39k texts) — 锁定为 Step 3 (`#005`) 主基座，不用于高频原型探索。
- `Qwen/Qwen3-1.7B` (`8bit` MLX `L16`, `bs=32`, `d=2048`): `18.1 texts/s` on 206-char slice；全量长度排序抽取 `39,176` 条（`mean=110.2 chars`）稳态均值达 **`37.8 texts/s`**，总耗时约 `17 min`（零下载、零 Colab CU）。
- `hfl/chinese-roberta-wwm-ext` (`fp16` MPS `L10`, `bs=64`, `d=768`): `67.7 texts/s`。
- 特征缓存在 `alchemy/data/rel_jepa_poc/cache_qwen3_1.7b_l16/`（`features_fp16.npy` + `text_keys.json` + `meta.json`），后续 `SubspaceBank` 全量训练 + 评测在 MPS 上仅需 **~90 秒**。

## 2. Scale-Invariance 修复与 `v0.1` (`main@161194c`) 核心数据
在保持 `poc_config.yaml` 全部 15 条预注册门控阈值 **100% 冻结** 下，修复了 `Run 0` (`main@ea371fe`) 的三处尺度失配缺陷：
1. `gated_sigreg_loss`: 改用标准化相关系数矩阵非对角 RMS（防止通过缩小 `std` 与 `D=128` 稀释惩罚）。
2. `l_recon`: 从原始 MSE（对模长 `192.9` 的 Qwen3 向量损失高达 `6.88`）改为余弦重建损失 `1 - cos`。
3. `cross_slot_orthogonality_loss`: 将 `cov_rms**2` 改为线性 `0.5 * cov_rms`，并设置 `w_sigreg=1.0, w_ortho=1.5, w_recon=0.2`。

**`v0.1` (`main@161194c`) 实测结果（10/15 PASS → `ITERATE_OR_DEFER_STEP3_UPGRADE`）**：
- 通过项（10）：`WMT21 Content R@10 = 0.9720` (`Content-Style = +0.3584`)、`Held-out Bible R@10 = 0.9965` (`Content-Style = +0.2995`)、`Literary Author Style Macro-F1 = 0.8654`、`Content Bible Translator Acc = 0.1043`（十分类近随机）、`PresenceGate Lit=0.9983 / Wiki=0.0028 (AUROC=1.0000)`、`g_content_wiki=1.0000`、`min_dim_std=0.5956`。
- 跨槽 HSIC：`content__style=0.0436` (PASS)、`content__residual=0.0416` (PASS)、`style__residual=0.0596`；控制变量消融 `E1`（强相关惩罚 `cov_rms=1.0`）可达到 **11/15** 且三对 HSIC 全部 `<= 0.0321`。
- 实机 `add_slot("stance_probe", freeze_existing=True)` 在 `v0.1` 检查点上完成 40 步真实特征训练：`max_frozen_param_delta = 0.0`、`max_roundtrip_abs_diff = 0.0`，新槽与三旧槽 HSIC 全部 `<= 0.0483`。

## 3. 未达标 5 项的实证边界与教训
1. **单节圣经十译本线性上限仅 `28.27%` (`L16`) / `29.52%` (`L6`)**：去除繁简字体与空格捷径后，孤立单句（约 30 字）中多数白话和合本系译文高度重合（`mandarin_1874=86.5%`，`cnv/ccv=9%`）。`Style` 槽取得 `30.03%`（已达基座线性上限 106%），3–5 节池化推理可升至 `36.3% → 41.5%`。未来多译本风格评测应以多句段落为单元，而非孤立短句对。
2. **内在流形维度 vs `slot_dim=128` 满秩要求 (`erank >= 32`)**：纯文风与残差的真实自由度低于 `128` 维；强推 `w_sigreg=2.5`（Variant C）虽可将三槽 `erank_ratio` 全部拉升至 `>= 0.27` 且 `cross_cov <= 0.0509`，但迫使 `Style` 槽借用语义维度完成 Gaussian 展开（`WMT21 Style R@10` 飙升至 `0.825`、`HSIC=0.098`）。后续 `v1` 应采用非对称槽位维数（如 `Content=128 / Style=32–48 / Residual=64`）。
3. **作家题材混杂**：保留名家有效评估类为 5 类（`丰子恺`仅 1 条被剔除），`5-NN` 局部近邻因作品题材重叠导致 `Content F1 = 0.686`（差 `Style` `0.1797`，微差 `0.02`）；而抑制近邻题材干扰的 `Nearest-Centroid` 指标上 `Style (0.8023) - Content (0.4546) = +0.3477`。

## 4. Step 3 (`#005`) 工程决策
- **不将完整 `rel_jepa SubspaceBank` 阻塞在 Step 3 (`#005` on `Qwen3-8B`) 关键路径上**，直接启动 `#005`。
- 已验证通过的 `PresenceGate`（`AUROC=1.0000`）与 `Content/Style` 余弦打分器可在 `#005` 数据挖掘中按需作为非阻塞前置粗筛辅助，**严禁作为 Step 3 的评估裁判**。
