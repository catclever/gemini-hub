---
title: z_god 的作用与「规划空间漂移」复盘
description: 'z_god (Z_truth) role analysis: in the original Phase 0-1.5 design it
  was simultaneously (1) the fused 5-teacher coordinate system, (2) the distillation
  target letting TinyCharEncoder produce Z_truth via masked pooling + out_proj, and
  (3) the planning space for Mamba+FlowMatcher AND the direct input to WeakDecoder
  - hence Phase 0 used char CE (Z had to be decodable). WeakDecoder failed on Z_pred
  errors, so Phase 4 introduced Z_clause (per-token PCA + Legendre) + left brain +
  translator for decoding, and Phase 5 right brain switched to predicting Z_clause,
  silently moving the planning space from semantic Z_truth to char-wave Z_clause (root
  of #044/#046). z_god/out_proj is now unused at inference; s = pre-out_proj Z_truth.
  New plan = original planning space (s) + new decoding stack (FM -> Z_clause -> left
  brain); Phase-0 CE requirement is a legacy of direct decoding.'
date: '2026-11-09'
---

# z_god 的作用与「规划空间漂移」复盘

> 来源：`docs/architecture_components.md`（Phase 0~1.5 原始设计）、#055 审计、代码核对。

## 1. 原始设计里 z_god（文档里叫 Z_truth）身兼三职
1. **坐标系**：Phase 0 用 SensoryFuser + GodEncoder 把 5 个 teacher（BGE、Qwen、Xiaobu、Youtu、Conan）的句向量融合成一个 1024 维的「真理坐标系」。
2. **蒸馏靶点**：Phase 0.5/1 让 TinyCharEncoder 从原始字符直接产出 Z_truth（带掩码平均池化 + out_proj），推理时不再需要 5 个大 teacher。
3. **规划空间 + 解码输入**：原始 Phase 1 里 Mamba 读 Z 序列、Flow Matcher 生成下一个 Z_pred、WeakDecoder（2 层自回归、无位置编码）直接把 Z 解码成文字。

## 2. 为什么 Phase 0 用交叉熵
因为当时文字是**直接从 Z 解码出来的**，Z 必须携带足以还原字面和长度的信息。交叉熵重建是当时架构的合理要求。代价是同一个空间既要语义、又要可逐字还原，两者天然冲突（还原要求区分同义句）。

## 3. 后来发生了什么：规划空间被惄悄换掉了
- WeakDecoder 撑不住 Z_pred 的微小误差（文档记录：陷入马尔可夫死循环、放大后 float16 溢出），解码成为瓶颈。
- 为解决解码，Phase 4 引入了逐字特征 → top-32 PCA → 勒让德得到的 **Z_clause**，配合左脑结晶器和 translator，解码精度大幅提升。
- Phase 5 右脑随之改为预测 Z_clause；池化和 out_proj 在 `encode_tokens` 里被丢弃。**规划空间从句子级语义空间 Z_truth，变成了字形空间 Z_clause。**
- 这就是 #044（Z_clause 里下一句条件均值≈全局均值）和 #046（规划有效、瓶颈在落字）的历史根源。

## 4. 现状
- z_god / out_proj 在当前推理链路里**完全没有使用**；它的影响只通过蒸馏保留在编码器的逐字特征 H 里（H 的带掩码平均必须能投影出 z_god）。
- s（H 的带掩码平均）就是 out_proj 之前的 Z_truth。

## 5. 对新方案的含义
- 新方案 = **原始设计的规划空间（Z_truth/s）+ 新的解码栈（FM → Z_clause → 左脑 → translator）**，取两代设计各自的长处。
- 既然「可逐字还原」已由 Z_clause 路径负责，语义空间不再需要携带字面细节；Phase 0 的交叉熵要求是旧架构的遗留。若日后重训编码器，应改用保持几何的目标（关系蒸馏 / 逐 teacher InfoNCE / 小权重词袋），或去掉 z_god 直接蒸馏 5 个 teacher。
