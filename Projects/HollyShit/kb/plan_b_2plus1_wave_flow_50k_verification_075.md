---
title: 'Plan B "2 + 1" Rolling Wave Flow Left Brain — 50k Verification (#075, conclusions
  revised after #077/#078)'
description: '50k-scale L4 verification of Plan B left brain on frozen P1 v2 step_16000.
  Translator32D is solved (99.97% token acc, robust to sigma=0.20). The left brain
  is NOT production-ready: all three decoding modes are nearly identical (unseen CharAcc
  26.6-26.8%; 2+1 wave only +0.7pt BigramF1), long clauses collapse (CharAcc 8.7%),
  and Train[:200] CharAcc is only 30.6% (gap +3.85%) = underfitting, not generalization
  success. RT s_pool is a char-bag metric (#077) and overstates fidelity (scrambled
  outputs score 0.92-0.96). Main suspected bottleneck: the left brain is conditioned
  on order-blind s_pool/z_god (role-swap cos 0.996), so it must recover word order
  from a bag; outputs show right chars in scrambled order. Next: conditioning-information
  ablation (s_pool / +slope / K=4 slots / full h_tokens) with order-sensitive metrics.'
date: '2026-11-22'
---

# Plan B "2 + 1" Rolling Wave Flow Left Brain — 50k Verification (#075)

> **Revised 2026-11-22 after #077/#078 (user-approved).** The original version concluded "confirming single-clause granularity + 2+1 Wave Flow for production Phase 4". That conclusion is withdrawn; the data below does not support production readiness.

## 1. Setup (unchanged)
- Frozen `charencoder_pt_v2_step_16000`; isolated Colab L4 (`holly_planb_wave`, 2944.9s).
- Corpus `corpus_planb_50k.jsonl`: Train 50,000 (35k short 6..30 chars + 15k long 31..80), Unseen Val 1,000 (694 short L<=32, 306 long 33..88), disjoint doc_ids.
- `BrocaWaveFlowLeftBrain`: d_flow=512, 6 layers, 8 heads, works in 32-D whitened `h_sub`; per-slot timesteps + AdaLN-Zero; cross-attention over [4 intent tokens from target (s_pool, z_god), ctx tokens]; 10,000 steps, batch 128 (25.6 epochs). Final loss 0.5768 (x1 0.153, adj 0.339, aux_ce 0.303, len 0.272).
- Code: `evals/verify_plan_b_wave_flow.py`, `dev_tests/test_plan_b_wave_flow.py`. Report: `brain/8fab1fa1-.../scratch/planb_verify_bundle/wave_report.md`.

## 2. Exp 1: ContinuousToTextTranslator32D — SOLVED
Token acc 99.97% (short 99.99%, long 99.96%), Valid/PAD 100% for noise sigma 0..0.20 (per-item PAD noise U(0,0.25)*sub_std, valid centers noiseless). 32-D `h_sub` -> text is not a bottleneck.

## 3. Exp 2: Left brain, 3 decoding modes on the same weights (1,000 unseen)
| Mode | CharAcc (pred / oracle len) | BigramF1 | RT s_pool wht |
|---|---|---|---|
| 1-shot parallel | 26.77% / 33.29% | 35.15% | 0.680 |
| B-1 blockwise W=6 | 26.63% / 32.65% | 34.24% | 0.665 |
| 2+1 rolling wave | 26.78% / 33.31% | 35.89% | 0.708 |
| 2+1, short <=32 | 34.75% / 42.86% | 42.33% | 0.741 |
| 2+1, long 33..88 | **8.72%** / 11.66% | 21.28% | 0.634 |
| 2+1, Train[:200] | 30.63% / 38.05% | 38.28% | 0.715 |

## 4. Revised interpretation
1. **Decoding mode barely matters.** 2+1 vs 1-shot: +0.01pt CharAcc, +0.7pt BigramF1. The earlier "2+1 wins across every axis" framing overstates sub-point differences.
2. **Underfitting, not a generalization win.** Train[:200] CharAcc is only 30.6%; the small train-val gap (+3.85%) means the model cannot even reconstruct training clauses, not that it generalizes well.
3. **Long clauses collapse** (8.7% CharAcc); short clauses are mostly char soup except formulaic lines (e.g. `1. Define your goals:`).
4. **RT s_pool is a char-bag metric and overstates fidelity.** #077 showed masked-mean `s_pool` = character bag (role-swap cos 0.996). Scrambled outputs score high: `建立清晰的沟通：与成个关团队员边的沟通渠道` RT 0.96; `BIOS set up.` -> `BestucI Sons` RT 0.918. Do not use RT s_pool as a primary metric; use order-sensitive metrics (CharAcc, BigramF1) plus a separate unigram-bag hit rate as a control.
5. **Main suspected bottleneck: the conditioning carries no word order.** The left brain is asked to recover order from an order-blind target vector (s_pool/z_god). Outputs show right characters in scrambled order, consistent with missing information rather than only missing capacity; longer clauses = bigger bag = more ambiguity, matching the long-clause collapse.
6. Exp 3 cavity: BigramF1 35.3% -> 28.6% at alpha=0.85 -> 11.1% at alpha=0.55.

## 5. Next step (proposed, not run)
Conditioning-information ablation on the same 50k setup: condition on (a) s_pool, (b) s_pool + parameter-free slope moment, (c) K=4 attention-pooled vectors from 992-D h_tokens, (d) full h_tokens (upper bound); compare CharAcc / BigramF1 / unigram-bag hit rate. Training (c) with a reconstruction loss is diagnostic only (is the information there?), not a definition of the semantic space.

## 6. Operational caveats for Colab CLI long runs (unchanged)
- `colab upload` fails with HTTP 500 above 16 MB: split into 10-15 MB parts, reassemble atomically (.tmp -> os.replace) with SHA-256 check.
- `colab exec` WebSocket handshakes can stall before line 1: boot sentinel print, 30s boot watchdog (180s on retry), 45s remote heartbeat, single `--timeout 0` stream with wall_timeout >= 7200s.
