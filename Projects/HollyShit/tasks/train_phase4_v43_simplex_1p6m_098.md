---
id: train_phase4_v43_simplex_1p6m_098
title: Phase 4 v4.3 纯 z_god 概率单纯形左脑 1.6M Omni 正式训练与毕业封板 (#098)
status: active
priority: high
tags:
- phase4
- pure-zgod
- v4.3
- simplex-flow
- 1.6m-omni
- production
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 4 v4.3 纯 z_god 概率单纯形左脑 1.6M Omni 正式训练与毕业封板 (#098)

## 任务目标与背景
Formal 1.6M Omni production training of Phase 4 v4.3 Pure-z_god Non-AR 8,000-D Probability Simplex Flow Left Brain (SimplexFlowBrocaV43, n_layers=8, d_flow=512, ~60.3M params):
- 100% pure z_god input (uses_h_perp_slots=False, zero h_perp), frozen P0 v4 & P1 v3 (online BF16 encoding on Basic_ZH/chunked_mixed_omni.parquet with strict exact-string deduplication against corpus_planb_50k Val-1000).
- 4 production upgrades: (1) token-bounded lossless micro-chunking (split_into_micro_chunks_by_tokens, max_chunk_tokens=12, max_canvas_len=16); (2) 4-state UTF-8 Viterbi legal readout (decode_simplex_utf8_viterbi) guaranteeing 100% valid UTF-8 sequences; (3) l_ref +-1 training jitter (25% prob) paired with decoupled valid_gate_head + 0.20*loss_ce_tail; (4) dual eval reporting 1-sample AND K=4 frozen P1 v3 Round-Trip reranking.
- 100,000 steps (effective batch 256, cosine LR 4e-4 -> 2e-5, warmup 2,000), atomic 3,000-step Drive rolling resume, 5-min PVE keepalive, mid-run Val-1000 scorecard + 12 examples every 25,000 steps, and final safetensors export to Drive checkpoints/p4_v43_simplex_1p6m/.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
