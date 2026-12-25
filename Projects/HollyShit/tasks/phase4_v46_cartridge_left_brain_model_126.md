---
id: phase4_v46_cartridge_left_brain_model_126
title: Phase 4 v4.6 Frozen-#098 + Mountable Cartridge/LoRA Left Brain Model & Sampler
  (Step 1 Card B)
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 4 v4.6 Frozen-#098 + Mountable Cartridge/LoRA Left Brain Model & Sampler (Step 1 Card B)

## 任务目标与背景
Depends on Card A (p15_en_bpe_cartridge_builder). Local code + unit tests only.

model/phase4_v46_cartridge_left_brain.py wrapping frozen #098 SimplexFlowBrocaV43 bit-exact. Per-beat mode switch (NOT joint 24k simplex): ZH/char mode = untouched #098 (k=1024 copy beats) or #098 + zero-init native PyTorch LoRA coarse_lora (k=128 free-gen beats, gated by Right Brain k routing, per graveyard #120 conditioned-not-mixed). EN mode = cartridge vocab_emb_en/vocab_head_en (passthrough rows copied from #098; piece rows from P1 descriptors), format head (lead_space/case), en LoRA (zero-init B), zero-init k-mode embedding, EN length head, ExactSpanPointer on re-segmented a_ids. Per-beat binary linear language gate (1024->2, noisy cos~0.65 coarse augmentation, optional z_macro). Sampler returns char-level gen_ids + gen_word_ids, word-level anti-stutter, omni bigram Best-of-K rerank. #097 non-AR within beat; P1 v3 + Right Brain v6.3 unchanged. Tests: unmounted/zero-init bit-exact vs #098, char-ID contract, mount/unmount.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量验证（dev 单次单测，复用）：`.venv/bin/python -m unittest tests.test_phase4_v46_cartridge_left_brain tests.test_p15_en_bpe_cartridge` → Ran 36, OK, 0 fail, 0 skipped, 4.38s（21 项 v4.6 新单测含真实 `#098` checkpoint CPU 逐比特一致性 + 15 项 `#125` 回归）。
- 审查优化项全部验证通过：(1) 去掉训练期 41 GFLOP/step 冗余 `piece_proj` 改为一次性正交投影初始化 `piece_emb`；(2) `neutralize_wordless_prior` 修复 Best-of-K 零词候选虚高加分；(3) 移除脱离模块树的长度预测器副本；(4) `save_adapter_weights(..., storage_dtype=torch.bfloat16)` 落盘体积 <0.55x（16k 约 85 MB，fp32 约 170 MB）。
- 参数量实测/估算（真实 `#098` `64.5M` 冻结）：`coarse_lora=2.21M (3.43%)`, `en_lora=2.21M (3.43%)`, `gate=4,098`, 16k EN 模式可训总计约 `22.4M (~34.8%)`（其中 `piece_emb 8.39M + en_vocab_head 8.96M` 属 16k 词表固有开销）。
- 交付：commit 已推 `origin/main`（见下条 SHA）。

- Commit SHA：`9117e1e` → `origin/main`（干净工作区）。
