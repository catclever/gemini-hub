---
id: p15_en_bpe_cartridge_builder_125
title: P1.5 Alphabetic BPE English Cartridge Builder & Serializer (Step 1 Card A)
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# P1.5 Alphabetic BPE English Cartridge Builder & Serializer (Step 1 Card A)

## 任务目标与背景
Step 1 Card A (post #124, both gates PASS). Local code + unit tests only (0 CU).

Deliverables:
- model/p15_en_bpe_cartridge.py: AlphaBPECartridge (HF tokenizers BPE, 16384 pieces on raw omni Train lowercase alphabetic word freq, NO web2 intersection, 26 letters guaranteed). Lossless pre-segmentation: [A-Za-z]+ runs split at camel-case transitions; per-slot factorized format (lead_space {0,1}, case {lower,Title,UPPER}); digits/punct/CJK/other = char passthrough slots reusing frozen #098 CharTokenizer ids via compact passthrough table; spaces absorbed into lead_space, extra whitespace explicit slots. Compact EN id space V_en = pieces + passthrough + pad. API: encode/decode round-trip, is_encodable, resegment_char_ids (a_ids for ExactSpanPointer), to_char_ids (char-ID external contract), unigram/bigram omni word prior logprob for Best-of-K rerank, save/load cartridge dir, P1 v3 piece descriptor builder (D5-style row init).
- training/build_p15_en_bpe_cartridge.py: build from omni jsonl (file or stdin), held-out val exclusion identical to #124 probe.
- tests/test_p15_en_bpe_cartridge.py.

KB: kb/p15_step075_bpe_vs_ww_and_lang_gate_124.md, kb/p15_step05_word_retrieval_and_cartridge_scope_123.md, graveyard #120/#123.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量验证（dev 单次单测，复用）：`.venv/bin/python -m unittest tests.test_p15_en_bpe_cartridge -v` → Ran 15, OK, 0 fail, 1.30s。
- CLI 样本构建（8k omni EN turns）：HF vocab 10,530（样本词不足 16k，min_freq=2 合并耗尽）、V_en=11,275（10,529 pieces + 741 passthrough + 5 specials）；val_omni_en 7,063 拍：coverage 100%、1-piece 89.2%、slots p50/p95=7/13、≤16 98.06%、encodable 99.01%、round-trip 100%；prior per-word logp natural -5.67 > repeated -6.12 > shuffled -7.48。
- 主代理真实 checkpoint 冒烟（MPS）：`make_p1_v3_encode_fn(kind='d5')` 对 10,529 pieces → (10529, 2440) fp32、全 finite、单位范数、7.6s；前 4k pieces 中 >0.95 余弦碰撞 0.10%。
- 约定：大小写子串切分 `[A-Z]+(?![a-z])|[A-Z][a-z]*|[a-z]+`，单大写字母记 Title；空格仅吸收 run 的最后一个为 lead_space；重音字母走 passthrough；repeat penalty（-6/-3 nats）为启发式默认值。
- 交付：commit `4a7f00a` → origin/main。全量 omni 16k 构建留待 #128。
