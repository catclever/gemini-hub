---
title: 反模式：冻结 P1 单词超网络「零样本挂未见新领域词卡带」证伪与 web2 过滤误删屈折词陷阱 (#123)
description: 'Graveyard #123: Frozen P1 v3 single-word descriptor hypernetworks (D1/D5/D6
  MLP or Ridge) CANNOT generalize zero-shot to strictly unseen word cartridges — unseen
  R@1 collapses ~10x (29.96%->3.14%) and loses to zero-param raw cosine (5.13%), while
  D5 ties non-P1 ASCII spelling D6 on seen words. Use modular pluggable trainable
  word cartridges (frozen-trunk row fine-tune for new domains) + word-level ExactSpanPointerSimplex
  for true zero-shot prompt OOVs; never filter omni word freq through 1934 web2 (drops
  plurals/-ed/-ing by ~13pp).'
date: '2026-12-25'
---

# 反模式：用冻结 P1 单词描述符超网络承诺「零样本挂全新未见领域词卡带」(`#123`)

## 实测证伪证据（Step 0.5，本地 MPS，8,192 候选池 = 6,169 已见 + 2,023 严格未见词）
- 冻结 `Phase 1 v3` 在整句上训练，单词 `z_god` 几乎不带词汇语义（`#122` 同义词 `0.433` ≈ 随机 `0.409`）。
- 在严格未见词检索中，所有学习型超投影映射（`D1 z_god` MLP、`D5 P1+h_sub` MLP、`D6 非 P1 拼写` MLP、闭式线性岭回归）相对已见词**断崖下跌 ~10 倍**（`R@1: 29.96% -> 3.14%`、`MRR: 0.401 -> 0.061`），且**全部输给零参数直接余弦基线 `Arm 0b`（`R@1 = 5.13%, R@20 = 19.27%`）**；同时 `D5` 与完全不含 P1 的 `D6` 纯拼写编码在已见词上打平（`29.96%` vs `29.88%`）。
- **结论与规避法则**：
  1. **严禁**再设计或承诺「冻结 P1 + 参数化超网络零样本即插即用未见新领域词卡带」。
  2. **正确方案**：按需挂载拆为两条诚实、高效的路径——(a) **模块化可插拔训练词卡带**（如 `en_core_16k.safetensors`，`D5` 初始化 + 可训练词行，按语言/领域自由挂载卸载；新增专业领域卡带时冻结左脑主干、仅微调新卡带行）；(b) **真正的零样本生僻词/专名/数字拷贝**由左脑词级 `ExactSpanPointerSimplex` 直接从 Prompt 原文拷贝完成。
  3. 构建核心词卡带时**严禁用 1934 `web2` 词典取交集**（会误删 `goals/tips/countries/created/following` 等常见屈折词导致覆盖率暴跌 ~13pp）；应直接按 `omni` 训练集词频 + 重复字母垃圾串过滤取 Top-16,384。
