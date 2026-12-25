---
title: Step 0 零成本探针：P1.5 词卡带描述符与切分覆盖率 (#122，修正版)
description: 'Step 0 probe (#122, corrected 2026-12-25): downgraded from ''STRONG
  GO'' to ''necessary conditions partly met, sufficiency untested''. Valid: on identical
  minimal pairs D5 (z_god+s_pool+first4/last4/4zone h_sub+len) fixes function-word
  (on/no 0.962 -> to/so 0.681) and anagram (0.958 -> 0.547) collisions; single-word
  P1 z_god carries almost no lexical semantics (synonyms 0.433 ~ random 0.409), so
  D5 distinctness is mostly spelling; one-char typos stay close (build/guild 0.874).
  Valid segmentation rows: M=4096 cov 87.4% / <=16 slots 89.7%, M=8192 cov 92.0% /
  93.0%. Invalid: M=16k/32k rows (alphabetical lexicon top-up beyond 12,319 corpus
  words) and the 14.5x collision ratio (different word sets). Next: Step 0.5 sentence
  z_god -> word retrieval probe for seen vs unseen words.'
date: '2026-12-25'
---

# Step 0 零成本探针实测：P1.5 可插拔词卡带描述符与双语切分覆盖率 (`#122`) — 修正版

> **2026-12-25 修正**：初版结论「STRONG GO / 16k 甜点 / 碰撞降 14.5 倍」存在实验设计缺陷，已降级为「必要条件部分通过，充分条件未验证」。

## 1. Provenance
- Local MPS, `0 CU` (`21.14s` + `16.21s`). Artifacts: `scratch/probe_p15_lexicon_foundation.py`, `scratch/probe_p15_out/{probe_p15_results.json, probe_p15_d5_results.json}`.
- Frozen `P1 v3` encodes `1,109 words/s` on MPS (16,384 words in `14.8s`).

## 2. 可信结论（同一组词、可直接比较）
- **对抗最小对（各描述符同词集）**：
  | 描述符 | 功能词最差 | 屈折均值 | 异位词均值 | 同义词均值 | 1 字符错字均值 |
  |---|---|---:|---:|---:|---:|
  | D1 `z_god` | `on/no=0.962` | 0.829 | 0.958 | 0.433 | 0.765 |
  | D2 `z_god+s_pool` | `on/no=0.953` | 0.807 | 0.950 | 0.385 | 0.748 |
  | D5 `0.7 z_god + 0.7 s_pool + 2.0 [first4+last4+4zone] h_sub + 0.5 len` | `to/so=0.681` | 0.626 | 0.547 | 0.244 | 0.743 |
- **单词 `z_god` 几乎没有词汇语义**：D1 同义词均值 `0.433` ≈ 随机功能词对 `0.409`，而异位词 `0.958`（再次印证 `#077` 字袋）。D5 的可区分性主要来自 `h_sub` 字符身份编码，任何拼写编码都能提供；D5 反而把同义词拉得更远（`0.244`）。
- **一字之差仍很近**（D5 `build/guild=0.874`、`tips/lips=0.847`）：词级解码新的错误形态预计是「真词替换」，`EnValid%` 看不出来。
- **切分（仅按词频排序有效的两行）**：`M=4,096` 覆盖 `87.44%`、槽数 p50/p95 = `8/21.5`、`<=16` 槽 `89.67%`；`M=8,192` 覆盖 `91.96%`、p50/p95 = `7/17.5`、`<=16` 槽 `92.99%`。大小写 `lower 74.45% / Title 22.03% / UPPER 2.09% / mixed 1.43%`，前导空格 `71.59%`。OOV 中仅 `~28–33%` 出现在 prompt。

## 3. 无效或被高估的结论
1. **`M=16,384 / 32,768` 两行无效**：`corpus_planb_50k` 训练集只有 `12,319` 个英文词，超出部分是按字母序从词典补的（非词频），「16k 甜点 / 16k≈32k 平台」是伪影。
2. **D1–D4 与 D5 的全局 NN 统计不同词集**（前者含 `xxx/hh` 垃圾串，后者词典过滤），「碰撞降 14.5 倍」不可直接比较。
3. **Part A 16k 词集约 1/4 是字母序 `a...` 生僻词填充**（最差对全是 `accidentality/accidentiality` 一类）。
4. **Part B 仅 271 拍**，`p99` 不可靠；`<=16` 槽比例 95% CI 约 ±2.5pp。

## 4. 未验证（决定成败的充分条件）
- 左脑能否在句子 `z_god` 条件下从 D5 描述符选对词（可学习性）；未见词零样本挂载；词级并行解码的重复/词序问题。
- 下一步 Step 0.5：句子 `z_god` → 词检索探针（已见/未见词 Recall@k，对照非 P1 拼写编码与纯 `z_god` 描述符），并用同一词频排序词集（omni 全量词频）重跑 D1–D5 + bootstrap CI。若未见词召回接近随机，放弃「零样本挂新领域」承诺，卡带退化为「训练过的核心词表 + prompt 微卡带（词级指针拷贝）」。
