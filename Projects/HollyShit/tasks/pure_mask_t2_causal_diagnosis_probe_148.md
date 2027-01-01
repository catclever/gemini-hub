---
id: pure_mask_t2_causal_diagnosis_probe_148
title: Pure t=0 T2 因果解耦、无偏流畅度与长拍抗坍缩诊断探针
status: active
priority: high
tags:
- phase5
- left-brain
- diagnostics
- 0-cu-mps
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Pure t=0 T2 因果解耦、无偏流畅度与长拍抗坍缩诊断探针

## 任务目标与背景
在进军 Colab 之前，于本地 Apple Silicon MPS（0.00 CU，~30–40 分钟）跑通三项因果与公平性排查探针，彻底厘清 #146 审计发现的 3 个关键坑：
1. 【坑 1：右脑噪声 vs 左脑容量解耦】复现完全同构的 T2_OracleGT_B1（b=1, LoRA r=16, 2.2M, 1600 steps, pure t=0, 25% prefix dropout, 冻结 #098 base diff=0.0），输入精确 GT z_god，并与复用的 T2_Arm1_B1 及 S0_Frozen098 构成完整 3×2 交叉矩阵（{S0, T2_Arm1, T2_OracleGT} × {GT z_god, Arm 1 z_god}），定量拆分 Val_CE_t0=4.295 中右脑噪声与左脑容量各自占比，并量化 Arm1 训出的左脑切回干净 GT z_god 时的分布失配代价；
2. 【坑 2：无偏外部成词率 + 短语复读 + 统一解码温度扫描】基于与 reasoning_cot_v6_sample_4k 零重叠的外部中文语料（wiki_filtered + dialogues_254k_clean）构建外部 CJK Bigram 参考表，新增短语级 3-gram/4-gram/子句循环复读率，并对 T2 执行多温度扫描（greedy T=0.0 / T=0.55 top_k=12 / T=0.85 top_k=40 / T=1.0 full）对照 S0；
3. 【坑 3：扩容抗 #092 坍缩风险预演 + 长拍延迟拐点】按字位统计 ΔCE(pos) = CE(z_swap, pos) - CE(z_true, pos) 与 token-level swap 胜率（覆盖 L<=20 与外部真实 L=24..40 长句），在 L=24..40 长句上实测 CondSwap margin 衰减，并用 synchronized MPS 墙钟实测 T2 vs S0 跨 L∈{8,12,16,20,24,28,32,40} 的真实延迟与前向次数拐点。

参考 KB：kb/pure_mask_t0_block_size_ladder_146.md、kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md、kb/graveyard/grave_parametric_r1024_manifold_denoiser_and_product_vq_139.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
