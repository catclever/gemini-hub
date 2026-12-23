---
title: 'Route A Phase A0 Probe: Coarse-Rank #098 Lower-Bound & Soft GS Right-Brain
  Verification (#115)'
description: '#115 Route A Step A0 local MPS probe (16m18s, 0 CU): (1) Zero-shot frozen
  #098 coarse-rank sweep locks k=64..128 sweet spot (k128: RT_cos 0.873, ValSemR@1
  94.5%, SwapWin 100%; k64: RT_cos 0.772, ValSemR@1 85.0%; k32 too lossy 56.5%; ridge
  tail negligible -> pure linear lift). (2) Soft GS (alpha~0.187) fixes #114 off-manifold
  crash (LiftWht 0.238-0.243 vs #114 hard GS 0.094, zero ''e|e'' crashes) while cutting
  CopyPrev 22.4%->1.2-1.5%, P2Osc 39.1%->8.8%, XSentRep 65.0%->20.4%, ProgAUC +0.051;
  native Val multi-sentence GT cos measured at raw=0.501 / wht=0.322 (vs chained 2-doc
  wht=0.048), so raise alpha cap toward ~0.55-0.60 in A2. (3) Right-brain coarse prediction
  remained ~0.22-0.25 at 300 steps -> Step A0.5 must calibrate real trained v6 right-brain
  coarse quality before A1.'
date: '2026-12-23'
---

# Route A Phase A0 Probe: Coarse-Rank #098 Lower-Bound & Soft GS Right-Brain Verification (#115)

- **Task**: `#115` (`probe_route_a_coarse_rank_and_soft_gs_115`), local Apple Silicon MPS (`976.6s` / `16m18s`), zero Colab CU, frozen `P1 v3` + frozen `#098` Left Brain.
- **Code**: `experiments/phase5_v6_reasoning/route_a_probe/{__init__,probe_modules,probe_runner}.py`, `tests/test_route_a_a0_probe.py` (`5/5 PASS` in `51.6s`).
- **Report**: `experiments/phase5_v6_reasoning/results/route_a_a0_probe_115/route_a_a0_report.{md,json}`.

## Part A0-1 — Zero-Training Frozen #098 Coarse-Rank Sweep (200 Unseen Val Beats + 64 Swap Beats)
PCA/SVD fitted in FP64 CPU on 1,600 `corpus_planb_50k.jsonl` train turns (`EVR`: `k32=0.398, k64=0.562, k128=0.757, k256=0.928`):

| Config | EVR | RawCos | WhtCos | CharAcc | BigramF1 | RT_cos | ValSemR@1 | NonStut | SwapWin% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| k32 | 0.3979 | 0.7309 | 0.6287 | 0.1173 | 0.1610 | 0.6614 | 0.5650 | 1.0000 | 98.4% |
| **k64** | **0.5615** | **0.8147** | **0.7426** | 0.1943 | 0.2809 | **0.7721** | **0.8500** | 0.9988 | **100.0%** |
| k64_ridge | 0.5615 | 0.8195 | 0.7491 | 0.1838 | 0.2807 | 0.7693 | 0.8300 | 1.0000 | 100.0% |
| **k128** | **0.7570** | **0.9027** | **0.8639** | 0.2477 | 0.4303 | **0.8728** | **0.9450** | 0.9981 | **100.0%** |
| k128_ridge | 0.7570 | 0.9050 | 0.8670 | 0.2577 | 0.4429 | 0.8734 | 0.9400 | 0.9985 | 100.0% |
| k256 | 0.9278 | 0.9718 | 0.9598 | 0.3954 | 0.6046 | 0.9331 | 0.9550 | 0.9931 | 100.0% |
| k1024_oracle | 1.0000 | 0.9994 | 0.9994 | 0.6376 | 0.7391 | 0.9595 | 0.9550 | 0.9937 | 100.0% |

Takeaways:
1. **`k=64..128` is the interface sweet spot** (`k=128` already clears `RT_cos=0.873`, `ValSemR@1=94.5%` zero-shot; `k=64` hits `ValSemR@1=85.0%`; `k=32` loses semantics at `56.5%`).
2. **Nonlinear curvature ridge tail (`_ridge`) adds negligible value** on `RT_cos`/`ValSemR@1` -> drop it and use pure linear `mu + c_k @ V_k.T`.
3. Note: `SwapWin=100%` here is under *clean* `c_k`; A1 MUST re-test `SwapWin` under *degraded/GTA* conditions (plus mean-condition ablation) to rule out `#092` posterior collapse.

## Part A0-2 — Coarse-Intent Right Brain & Soft GS Deflation (300 steps, bs=32, 240 Val turns)
**Native vs Chained Cross-Sentence GT Reference** (`corpus_planb_50k.jsonl` Val):
- Native multi-sentence pairs (`n=101`): **`raw_cos = 0.5010` (med `0.4887`), `wht_cos = 0.3223` (med `0.2886`)**
- Chained same-domain 2-doc pairs (`n=143`): `raw_cos = 0.3105`, `wht_cos = 0.0483`
- Mixed 240-val average reported in runner: `0.1617`. Future progression evals MUST separate native multi-sentence turns from chained 2-doc turns.

| Arm | alpha | Cos@32 | Cos@64 | Cos@128 | NN@k | LiftWht | CopyPrev% | P2Osc% | XSentRep% | MacroCos | ProgAUC | IntraR@1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rb_coarse_no_gs_k128 | 0.000 | 0.2683 | 0.2291 | 0.1947 | 0.5373 | 0.2476 | 22.39 | 39.12 | 64.95 | 0.7597 | 0.5045 | 0.2370 |
| rb_coarse_soft_gs_k128 | 0.187 | 0.2427 | 0.2109 | 0.1816 | 0.5446 | 0.2382 | 1.48 | 8.78 | 20.39 | 0.6848 | 0.5556 | 0.2601 |
| rb_coarse_soft_gs_k64 | 0.187 | 0.2523 | 0.2196 | N/A | 0.6280 | 0.2428 | 1.19 | 19.77 | 26.71 | 0.7226 | 0.5541 | 0.2684 |

Takeaways:
1. **Soft GS (`alpha ≈ 0.187`) eliminated `#114`'s off-manifold crash**: `LiftWht` stayed at `0.238–0.243` (vs `#114` hard GS `0.094`), zero `'e | e'` 2nd-sentence crashes in closed-loop showcase, while cutting `CopyPrev 22.4%->1.2–1.5%`, `P2Osc 39.1%->8.8%`, `XSentRep 65.0%->20.4%`, and lifting `ProgAUC +0.051`. Because native `wht_cos ≈ 0.322` while soft GS left `MacroCos ≈ 0.685`, raising the learnable `alpha` cap from `0.35` to `~0.55–0.60` is warranted in A2.
2. **Coarse-target prediction did NOT automatically raise Right-Brain accuracy**: 300-step `Cos@32/64/128` is only `0.25/0.22/0.18` (`LiftWht=0.24`, same as `#114` baseline `0.234`), leaving a massive gap vs frozen `#098`'s clean `k=64` (`wht_cos=0.743`) / `k=128` (`0.864`). Before running A1 on Colab, Step A0.5 must measure the real trained v6 Right Brain's (`step 7000` local checkpoint) teacher-forced and rollout `Cos@k` distribution to calibrate A1 degradation & GTA pairing.
