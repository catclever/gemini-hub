---
id: probe_p15_word_descriptor_and_bilingual_seg_122
title: Step 0 本地零成本探针：P1 单词描述符区分度与双语切分覆盖率实测
status: completed
priority: high
tags:
- phase1.5
- phase4
- probe
- lexicon
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Step 0 本地零成本探针：P1 单词描述符区分度与双语切分覆盖率实测

## 任务目标与背景
Step 0 (0-CU local MPS) empirical foundation probe for P1.5 On-Demand Mountable Lexicon Cartridges before writing any production code:
1. Measure frozen Phase 1 v3 single-word descriptor distinguishability across 4 designs (`z_god`, `z_god+s_pool`, `z_god+s_pool+4-zone h_sub spelling`, `h_sub_only`) on 16k real English words + 5 adversarial minimal-pair suites (1-3 char function words, inflections, #077 anagrams like listen/silent & form/from, synonyms, 1-char typos) + 2,000 strictly held-out unseen words.
2. Audit real English Val beat segmentation (`corpus_planb_50k.jsonl`, Train-only cartridge build vs strict Val evaluation) across M in {4k, 8k, 16k, 32k}: word coverage, slot count p50/p90/p95/p99, factorized (leading_space + case) vs unfactorized inflation, OOV char-fallback rate, and prompt-overlap coverage.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：本地 Apple Silicon MPS 零成本实测（`probe_p15_lexicon_foundation.py` `21.14s` + `D5` 复验 `16.21s`，`0 CU`，编码速度 `1,109 words/s`）：
   - 证伪朴素 `D1 (z_god)` / `D2 (z_god+s_pool)`（16k 词 `>0.95` 碰撞高达 `41.77%` / `34.88%`，`on/no=0.962`，`#077` 异位词 `0.958`）；
   - 锁死最优无参描述符 **`D5` (`0.7*z_god + 0.7*s_pool + 2.0*[首4+尾4+4区]_hsub + 0.5*len`, `2440-D`)**：`PR=70.71`、`PC1=4.51%`、16k 净词 `>0.95` 碰撞仅 `2.87%`、**2,000 严格未见词 `>0.95` 碰撞仅 `0.75%` (`nn_p50=0.7621`)**、短功能词最差 `to/so=0.6814`、屈折词均值 `0.6262`、`#077` 异位词降至 `0.5470` (`dairy/diary=0.7899`)。
   - 严格未见 Val 英文拍（271 拍）切分：`M=16,384` 词覆盖率 **`94.82%`**（加 Prompt 微卡带 **`96.26%`**），每拍槽位中位数压到 **`7.0` 槽**（`p95=16.0` 槽，**`95.2%` 落在 `<=16` 槽内**），因子化格式头（`lead_space × {lower, Title, UPPER}`）覆盖 **`98.57%`** 英文词。
2. **交付与环境流向**：实测结论与选型已写入知识库 `kb/p15_mountable_lexicon_step0_probe_122.md`，结果归档于会话 `scratch/probe_p15_out/{probe_p15_results.json, probe_p15_d5_results.json}`（源码仓库保持干净）。

## 复盘修正（2026-12-25）
- 初版「STRONG GO / 16k 甜点 / 碰撞降 14.5 倍」降级：`M=16k/32k` 两行因训练集仅 `12,319` 英文词、其余按字母序补词而无效；D1–D4 与 D5 全局 NN 统计非同一词集。
- 可信部分：同词集对抗最小对（D5 解决功能词/异位词碰撞）、`M=4k/8k` 切分覆盖率、大小写/前导空格分布。
- 新发现：单词 `z_god` 几乎无词汇语义（同义词 `0.433` ≈ 随机 `0.409`）。KB 已原地更正。
