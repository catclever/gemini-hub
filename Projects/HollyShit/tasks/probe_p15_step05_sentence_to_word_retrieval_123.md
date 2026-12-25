---
id: probe_p15_step05_sentence_to_word_retrieval_123
title: Step 0.5 决定性探针：句子 z_god 到已见/未见词检索可学习性与同词集干净复测
status: completed
priority: high
tags:
- phase1.5
- phase4
- probe
- lexicon
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Step 0.5 决定性探针：句子 z_god 到已见/未见词检索可学习性与同词集干净复测

## 任务目标与背景
Step 0.5 (0-CU local MPS) decisive sufficiency probe for P1.5 Mountable Lexicon Cartridges:
1. Sentence/Beat `z_god` -> Word Retrieval Probe (testing learnability & true zero-shot unseen-word cartridge mounting):
   - Encode real English beats (Train vs strictly held-out Val) with frozen `P1 v3` `z_god` (whitened with exact `#098` stats).
   - Fit a regularized bilinear/ridge projector (`z_beat_wht -> d_word`) ONLY on `seen` words (e.g., top corpus words), NEVER seeing held-out `unseen` words!
   - Measure Recall@1 / Recall@5 / Recall@20 / MRR on held-out beats for BOTH (a) `seen` words and (b) strictly `unseen` words (including hard 1-char edit-distance distractors like `build/guild`, `tips/lips` injected into the candidate pool!), comparing 4 arms:
     - `Arm 0 (Zero-Param Baseline #080)`: direct raw cosine `cos(z_beat, z_god(w))` (zero training) + random chance floor.
     - `Arm 1 (D1 z_god only)`: fitted map `z_beat -> z_god(w)`.
     - `Arm 2 (D5 P1 semantic + exact-edge h_sub)`: fitted map `z_beat -> D5(w)`.
     - `Arm 3 (Non-P1 Pure Deterministic Spelling Code)`: fitted map `z_beat -> pure one-hot/sinusoidal ASCII char-slot spelling code(w)` (proving whether P1 adds anything over a raw spelling code!).
2. Clean Apples-to-Apples Part A & Part B Re-run:
   - Single identical lexicon-cleaned, corpus-frequency-ranked word set across D1..D5 (zero `xxx/hh` junk, zero alphabetical `a...` filler!).
   - Full English corpus frequency sweep (`M=4k, 8k, 16k, 32k` if full omni is available, else exact corpus-bounded `M` with honest note) + 1,000-resample bootstrap 95% CIs on Val coverage and `<=16`-slot rate.

Decision Rule:
- If strictly unseen-word Recall@k is substantially above random AND beats zero-param `cos(z_beat, z_god(w))` cleanly (and distinguishes hard 1-char distractors), keep zero-shot unseen cartridge mounting as a live goal.
- If unseen-word Recall@k collapses near chance / fails hard 1-char distractors, drop the zero-shot new-domain cartridge promise and scope P1.5 cleanly to "trained core word cartridge + prompt micro-cartridge via word-level pointer copy".

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：本地 Apple Silicon MPS 零成本实测（`omni_knowledge_corpus.jsonl` 全量 1,072,247 行流式词频 `127.0s` + `probe_p15_step05_retrieval.py` `191.68s`，exit 0，`0 CU`）：
   - **同词集 Part A (`16,384` `omni` 词频排序净词)**：`D5` 碰撞率最低（`>0.95` 仅 `0.74%`, `PR=68.91`），优于 `D6` 纯拼写（`1.58%`）、`D3b`（`2.28%`）、`D2`（`26.46%`）、`D1`（`35.42%`）。
   - **Part C 决定性检索对照（`8,192` 池 = `6,169` 已见 + `2,023` 严格未见词，95% bootstrap CI）**：
     - 零样本未见词：**证伪**（`Arm2 D5` `R@1=3.14% [2.1,4.3]`, `R@20=17.59%`，输给零参数 `Arm0b` `R@1=5.13% [3.8,6.6]`, `R@20=19.27%`；线性岭回归仅 `0.42%`）；
     - 已见词 + 粗秩 `k=128` + 1-char 错字防御：**强通过**（`Arm2 D5` `k1024`: `R@1=29.96%, R@5=51.77%, R@20=67.73%, 1c Win=95.37%`；`k128`: `R@1=26.26%, R@20=65.04%, 1c Win=95.09%`）。
   - **Part B 意外收获**：实证抓出 `web2` 词典过滤会误删复数/`-ed`/`-ing` 屈折词导致覆盖率掉 ~13pp；正式建卡带改为 `omni` 原始词频 + 重复字符垃圾过滤。
2. **交付与环境流向**：结论与反模式已分别沉淀至 `kb/p15_step05_word_retrieval_and_cartridge_scope_123.md` 与 `kb/graveyard/grave_p1_zeroshot_unseen_word_hypernetwork_123.md`，原始结果保存于会话 `scratch/probe_p15_out/probe_p15_step05_results.json`（代码仓库保持干净）。
