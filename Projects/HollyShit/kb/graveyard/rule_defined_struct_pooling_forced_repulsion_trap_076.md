---
title: 规则定义的结构池化：强行推远 + 同源测试导致结论虚高 (#076 复盘)
description: 'Graveyard #076: Self-supervised structural pooling heads (MultiMoment/RoleQuery/Hybrid)
  trained with hand-written perturbation rules (span swap, negation insert/remove)
  and forced cosine repulsion (cos <= -0.45) only learned the rules: no double-negation
  composition, 1st-order slope tracks surface order not semantic roles (passive/topicalization
  would be misjudged), negatives always share the same character bag, forced negative
  cosine puts same-topic opposite-stance pairs farther than unrelated pairs, and the
  curated test verbs overlapped the generator''s pivot list, inflating the 66.7% triplet
  win rate. Only Exp1 (parameter-free: h_tokens keep order, mean pooling cancels it)
  is trustworthy. Heads discarded by user decision.'
date: '2026-11-21'
---

# 规则定义的结构池化：强行推远 + 同源测试导致结论虚高 (#076 复盘)

## 背景
#076 在冻结 P1 v2 `step_16000` 的 992 维补空间上，训练了三种非交换池化头（`MultiMoment` / `RoleQuery` / `HybridRoleMoment`），用手写规则造自监督样本（正序词块/主宾互换、否定词插删），并强制把互换/否定样本的余弦推到 `<= -0.45`。报告称 12 道对抗三元组胜率 66.7%，超过 BGE 8.3% / GTE 16.7%。

## 为什么结论不可信（用户指出 + 自查）
1. **强行推远是人为定义的几何**：负余弦目标让「喜欢苹果 / 不喜欢苹果」比「喜欢苹果 / 量子力学」还远，同话题、反立场被当成比无关更不相关；真实否定是有程度的。
2. **不可组合**：损失只学到「出现否定词 -> 推开」，没有「翻两次 = 不翻」的约束，双重否定（不是不喜欢）预计判错。
3. **1 阶斜率矩只看表层顺序**：被动句（老鼠被猫追）、话题化（这本书我看过）会被误判成语义相反。
4. **负样本永远同字异序**：模型可能只学会「同一袋字换顺序就推开」，换主宾同时换措辞的情况完全没测。
5. **测试集与生成规则同源**：生成器的枢纽动词表（追/绝杀/借给/递给…）与 12 道三元组用词高度重合，66.7% 偏乐观。
6. **合体向量重复计票**：`z_god` 本质就是 0 阶平均的线性读出，而结构头自身也含 0 阶分支 `m0`，`[z_god || head]` 拼接等于给 0 阶平均额外加权，所以越拼越钝。

## 唯一可靠的结论
实验一（零参数）：6 层 RoPE 编码器的 `h_tokens` 保留了语序信息，算术平均把它抵消了（12 组主宾互换：`z_god` 余弦 `+0.988`，992 维 1 阶斜率矩 `+0.053`）。

## 规则
- 不要用手写扰动规则 + 强制负余弦去定义「语义」；监督信号应来自真实语义（人工标注同义数据、对语序敏感的教师、或下游重建/生成任务本身）。
- 结构差异应用相对排序（同义 > 字面相近但意思不同），不要强推绝对负值。
- 测试集必须独立于训练规则构造，并覆盖双重否定、被动/话题化、换主宾+改写。
- #076 训练出的池化头未落盘，已按用户决定废弃。
