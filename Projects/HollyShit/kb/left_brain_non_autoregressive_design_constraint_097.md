---
title: 左脑设计约束：拍内非自回归、自回归只在右脑层级 + 32-D 字空间不可插值 (post-#096)
description: 'User decision 2026-12-09: Left Brain must be NON-autoregressive inside
  a beat (AR lives only at Right Brain beat level); reject SONAR/LCM-style char AR
  decoders. Root cause of #096 char soup: paraphrases are close in z_god (interpolable,
  P0 v4 MidpointCos=0.919) but far apart in per-position 32-D char identity space,
  so continuous flow''s conditional-mean regression lands between chars. Preferred
  direction: discrete masked iterative decoding (MaskGIT/MDLM-style) inside a beat
  with pure z_god input.'
date: '2026-12-09'
---

# 左脑设计约束（#096 之后，公主 2026-12-09 确认）

## 1. 自回归只在右脑层级
- 右脑负责一拍一拍往前推进（拍级自回归）。
- 左脑只负责**一拍内部**把一个纯 `z_god`（+ 真实上文）说成字，必须**非自回归**。
- 明确拒绝：SONAR / LCM 风格的逐字自回归解码器（即使配 word dropout 和字符 LM 先验）。

## 2. 为什么 z_god 可以插值、32-D 字空间不行
- `z_god` 是语义空间：P0 v4 毕业验收 MidpointCos=0.919；同义改写在 z_god 中彼此靠近，取均值仍是同一个意思。
- 32-D 字空间是字形身份码本：约 8000 个字被训练成尽量均匀分开的孤立点（P1 v3 32-D PR=31.88/32、CharTop1=100%），字与字之间没有中间字，邻居也不按语义排。
- 同义两句在 z_god 里近，但逐位置的字序列相距很远（同一位置一个是“团”一个是“伙”）。连续 Flow/MSE 回归学到的是条件均值，在 z_god 里没问题，在字空间里落在两字之间，经声带取整就成了怪字。这是 #093/#096 汤字（Train[:200] 仅 40.9%-44.7%）的根因。

## 3. 推荐方向
- 拍内**离散掩码多轮落字**（MaskGIT / MDLM / BD3-LM 风格）：未定位置为 [MASK]，输出词表上的分类分布，每轮只锁定少量高置信字（从分布中选一个，不做坐标平均），已锁定的字作为后续轮的条件。
- 可保留：纯 z_god 条件、4 轮→6-8 轮锚点锁定框架、ExactSpanPointer（#040 位置无关）、拍切分；长度可直接预测 PAD/EOS。
- 代价：左脑直接出字 ID，P2 v3 Translator32D 不再是必需出口（可选择把选中字的精确 32-D 坐标送入 P2 以保留形式接口；W_sub 可用作字嵌入初始化）。
- 已知风险：同一轮并行落的字彼此不可见，可能出现混搭（如“团伴”）；对策是每轮少量落字、多轮迭代。
