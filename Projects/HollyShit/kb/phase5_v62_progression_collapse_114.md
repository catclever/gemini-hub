---
title: Phase 5 v6.2 Turn-Wide GS Progression & Subspace-RVQ Collapse Verification
  (#114)
description: '#114 local MPS 3-exp verdict (corrected 2026-12-23 for native vs chained
  cross-sent cos): (1) Principal-256 Subspace RVQ 32x2 is decodable by frozen #098
  (wht_cos 0.932, BigramF1 80.5% / RT_cos 95.9% retention) while naive full-1024 RVQ8
  fails (38.1%); (2) GS deflation drives CopyPrev/Period2/CrossSentRepeat traps 51.9/29.6/48.4%
  -> 0/0/0% and ProgAUC 0.482->0.558, but hard 100% u_macro deflation degrades fidelity
  (micro_wht_cos 0.234->0.094, ManifoldNN 0.551->0.390, 2nd sent -> ''e''; true native
  Val cross-sent cos is raw=0.501 / wht=0.322, vs chained 2-doc wht=0.048); (3) right-brain-side
  64-code RVQ collapse is worse than continuous flow in closed loop (ManifoldNN 0.361/0.344,
  CL_SemR1 0.125 vs 0.333). Next: Route A (coarse-conditional left brain) + soft GS
  calibrated to native wht_cos ~0.32.'
date: '2026-12-23'
---

# Phase 5 v6.2 Turn-Wide GS Progression & Subspace-RVQ Collapse Verification (#114)

- **Task**: `#114` (`verify_phase5_v62_turn_gs_progression_and_subspace_rvq_collapse_114`), local Apple Silicon MPS, zero Colab CU, frozen `P1 v3` + frozen `#098` Left Brain.
- **Code**: `experiments/phase5_v6_reasoning/v62_prog_collapse/modules.py` (`TurnSpokenSubspaceDeflator`, `SubspaceRVQTokenizer`, `CoupledSubspaceCollapseHead`, `GeodesicFreeFlowHeadV62`, `CompactProgressionPlannerV62`), `runner.py`, `tests/test_phase5_v62_progression_and_collapse.py` (5/5 PASS, 104.3s).
- **Run**: `python -m experiments.phase5_v6_reasoning.v62_prog_collapse.runner --device mps --exp2_steps 300 --exp3_steps 300 --batch_size 32` (47m23s), data = 1,600 train / 240 val multi-sentence turns from `corpus_planb_50k.jsonl`.
- **Report**: `experiments/phase5_v6_reasoning/results/v62_prog_collapse_114/v62_progression_collapse_report.{md,json}`.

## Exp 1 — Subspace RVQ fidelity through frozen #098 (64 unseen val beats)
| Config | wht_cos | BigramF1 (ret) | RT_cos (ret) |
|---|---:|---:|---:|
| oracle_clean_p1 | 0.9994 | 0.7617 (100%) | 0.9629 (100%) |
| naive_full1024_rvq8 | 0.6937 | 0.2905 (38.1%) | 0.7732 (80.3%) |
| subspace_p256_rvq16x2 | 0.8504 | 0.4766 (62.6%) | 0.8820 (91.6%) |
| subspace_p256_rvq16x3 | 0.9042 | 0.5696 (74.8%) | 0.9084 (94.3%) |
| **subspace_p256_rvq32x2** (EVR 0.928) | **0.9323** | **0.6132 (80.5%)** | **0.9238 (95.9%)** |

Rule: discretizing z_god must go through a principal subspace + grouped RVQ (rate-distortion); full-1024 single-group RVQ is falsified.

## Exp 2 — Horizontal progression (240 val turns)
| Arm | CopyPrev | Period2 | CrossSentRep | MacroCos | ProgAUC | micro_wht_cos |
|---|---:|---:|---:|---:|---:|---:|
| v6_static_baseline | 51.89% | 29.61% | 48.41% | 0.7259 | 0.4819 | 0.2343 |
| v62_intra_sent_gs | 0.0% | 0.0% | 0.0% | 0.7100 | 0.5583 | 0.1192 |
| v62_turn_wide_gs | 0.0% | 0.0% | 0.0% | 0.3627 | 0.5316 | 0.0942 |

## Exp 3 — Closed loop with frozen #098 (24 val + 8 showcase)
| Arm | ManifoldNN | CL_SemR@1 | DistBigram | P2Echo | XSentOvlp | Runaway |
|---|---:|---:|---:|---:|---:|---:|
| cl_static_cont_flow | 0.5509 | 0.3333 | 76.7% | 1.2% | 9.1% | 0.0% |
| cl_turn_gs_cont_flow | 0.3903 | 0.2083 | 88.1% | 1.2% | 0.3% | 4.2% |
| cl_turn_gs_wiring_a_bridge | 0.3607 | 0.1250 | 91.5% | 0.0% | 0.7% | 0.0% |
| cl_turn_gs_wiring_b_direct_rvq | 0.3438 | 0.1250 | 79.0% | 16.4% | 6.0% | 12.5% |

Showcase (`AI数据分析小贴士`): static = `可以提供应用分析。具体数据化的应用方法。…以下是一些建议的方法：1. 软测：数据，需求。`; turn_gs = `…以下是一些可能常用的方现行1. 分析建议： es`; Wiring A = topic-drifted fragments; Wiring B = `是学是学是学学，`. English showcase prompts are symbol garbage in all arms (training subset ~all Chinese, 300 steps).

## Mechanistic conclusions (Corrected 2026-12-23 after #115 native-vs-chained measurement)
1. **GS deflation works as an anti-repetition mechanism** (all three traps -> 0%, ProgAUC +0.05~0.08), but **hard 100% deflation of u_macro at s>=1** (`deflator.deflate(u_macro)` in `rollout_turn`) combined with `GeodesicFreeFlowHeadV62` + strong post-output NCE degrades prediction fidelity (`micro_wht_cos 0.234->0.094`, closed-loop `ManifoldNN 0.551->0.390`, 2nd sentence collapses to `'e'`).
   - *Erratum on GT Cross-Sentence Cosine*: An earlier draft assumed whitened adjacent sentences had cos 0.5–0.7. Empirical measurement on `corpus_planb_50k.jsonl` Val shows: **native multi-sentence pairs (`n=101`) have `raw_cos = 0.5010` (med `0.4887`) and `wht_cos = 0.3223` (med `0.2886`)**, whereas **chained 2-doc pairs (`n=143`) have `raw_cos = 0.3105` and `wht_cos = 0.0483`** (mixed 240-val average `0.1617`). Thus native consecutive sentences still keep `wht_cos ≈ 0.32` (not 0.0, and not 0.5–0.7), while hard 100% deflation forces exact orthogonality and also confounds the loss with head-type differences (`ModeQuerySubspaceGeodesicHeadV5` vs `GeodesicFreeFlowHeadV62`). Use soft deflation calibrated toward native `wht_cos ≈ 0.32` (verified in `#115` to preserve `Lifted_Full_WhtCos = 0.238–0.243` and eliminate `'e | e'` crashes).
2. **Right-brain-side discrete RVQ collapse is the wrong place** with a frozen #098: #098 is a precise literal-fingerprint decompressor (cavity sweep: alpha 0.85 -> BigramF1 0.524), so the collapse head must predict 64 coupled 1024-way codes jointly; a GRU AR head under limited data produces code combinations off the sentence manifold (ManifoldNN 0.36/0.34 < continuous 0.55). Wiring A also had train/inference mismatch (trained on GT Principal-64 + un-deflated sent_macro; inferred on predicted coarse + deflated u_rem). Wiring B underfit (CE 3.11) and collapsed to frequent codes.
3. **Architectural implication**: the coarse-intent -> fluent-sentence collapse belongs in the LEFT brain (which already has ctx_tokens language prior and simplex-flow mode commitment), not as a re-implemented AR LM between the hemispheres -> Route A.
