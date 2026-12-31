---
title: '反模式与终局门禁结论：加大 #098 NAT 迭代锁定 (S1) 与注入检索措辞脚手架 (S2) 均无法消除并行词汤 (#140)'
description: '#140 0-CU inference-only MPS gate (3061.9s) triggers STOP_NAT_LIMIT_ASK_USER_FOR_AR_DECISION:
  scaling #098 NAT rounds 4->8->12 & K 4->16 plateaued at +0.012 RT (0.756->0.768
  at 16x cost), and injecting top-3 disjoint Train phrasing scaffolds into #098 a_ids/a_tokens
  (S2, verified 1:1 bank cos=1.00000) lifted only +0.004 RT (0.759) despite 66.9%
  scaffold token reuse because parallel NAT mashed tokens from all 3 scaffolds into
  scrambled hybrids (''To The solve finding problem'', ''Locationscor''). Closes the
  loop on #118/#136/#139/#140: Colab #141 NAT training cancelled; breaking phrasing
  collision requires intra-beat sequential token commitment (tiny <=12-char AR Left
  Brain) or literal sentence selection.'
date: '2026-12-31'
domain: architecture/phase4-left-brain-nat
---

## Context & 0-CU Inference Gate (`#140`, Apple Silicon MPS, `3061.9s` / `51m09s`, `0.00 CU`, Zero Training)

Controlled 4-arm inference-only probe ([nat_commitment_scaffold_probe.py](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/nat_commitment_scaffold_probe.py), tests [test_nat_commitment_scaffold_probe.py](file:///Users/kael/workbench/HollyShit/tests/test_nat_commitment_scaffold_probe.py) `5/5 PASS` in `1.284s`, report [nat_commitment_scaffold_report.md](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/nat_commitment_scaffold_140/nat_commitment_scaffold_report.md)) testing whether `#098` NAT's existing iterative locking mechanism (`S1a/S1b`) or injecting top-3 real Train phrasing scaffolds into `#098`'s copy-pointer pool `a_ids/a_tokens` (`S2`, verified 1:1 bank alignment `N=59,659`, `min_cos_wht=1.00000`) resolves keyword soup under Arm 1's continuous predictions (`coarse_proj_k=None`, pure Chinese full `1024-D`, `16` held-out ZH Val + `3` ZH Showcase).

## Empirical Scorecard (`S0` vs `S1a` vs `S1b` vs `S2`)

| Arm | `R / K` | `ZH Val CL RT` (`Δ vs S0`) | `ZH Sc RT` | `CL SemR@1` | `EntRec` | `NonStut` | `TrainVCR` | `ScReuse / ScHighOv / ScExact` | `Elapsed` |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `S0_Baseline_R4_K4` | `4 / 4` | **`0.756`** | `0.736` | `81.2%` | `10.2%` | `99.7%` | `1.4%` | - | `110.8s` |
| `S1a_Commit_R8_K16` | `8 / 16` | **`0.769` (`+0.013`)** | `0.753` | `81.2%` | `4.1%` | `99.8%` | `2.1%` | - | `964.7s` |
| `S1b_Commit_R12_K16` | `12 / 16` | **`0.768` (`+0.012`)** | `0.762` | `81.2%` | `4.1%` | `99.9%` | `1.4%` | - | `1765.4s` |
| `S2_Scaffold_Top3_R4_K4` | `4 / 4` | **`0.759` (`+0.004`)** | `0.755` | `81.2%` | `6.1%` | `99.5%` | `1.5%` | `66.9% / 1.5% / 0.0%` | `215.5s` |

## Definitive Root-Cause Verdict (`STOP_NAT_LIMIT_ASK_USER_FOR_AR_DECISION`)

1. **FALSIFIED — Scaling `#098` NAT Iterative Locking (`S1a/S1b`: `4 -> 8 -> 12` rounds, `K=4 -> 16` RT-reranked)**:
   - Spending `8x–16x` more inference compute (`110.8s -> 1765.4s`) saturated at `+0.012` RT (`0.756 -> 0.768`), dropped `EntRec` (`10.2% -> 4.1%`), and left every single Chinese output as unreadable keyword soup.
2. **FALSIFIED — Injecting Top-3 Real Phrasing Scaffolds into `#098` Copy-Pointer Pool (`S2`)**:
   - `#098` genuinely attended to the injected scaffold spans (`Scaffold_Token_Reuse_Rate = 66.9%` Val / `60.4%` Showcase, `80–100%` on individual beats), yet `CL RT` barely moved (`0.756 -> 0.759`, `+0.004`).
   - Visual beat-by-beat inspection proves WHY: without sequential token-to-token causal commitment, `#098` mashed characters from all 3 scaffolds simultaneously into scrambled hybrids (`"质数的定义："` + `"其基本原理是将数据记录于"` -> `"它质数中的基本定义："`; `"To solve the problem of finding all"` -> `"To The solve finding problem"`; `"locations"` + `"correspondi"` -> `"Locationscor"`).
3. **Final Architectural Boundary Established Across `#118 + #135 + #136 + #139 + #140`**:
   - Under continuous off-exact Right-Brain predictions, **no inference-only NAT refinement (`S1`), no copy-pool phrasing scaffold (`S2`), no blind continuous `R^{1024}` denoiser (`#139`), and no coarse NAT fine-tuning (`#118`)** can eliminate parallel NAT phrasing collision.
   - Only two ways exist to break phrasing collision: (a) **Intra-beat lightweight autoregressive / sequential token commitment** (e.g., tiny `<=12`-char AR Left Brain conditioned on `z_god`, while keeping the Right Brain 100% 1-beat-per-sentence latent recurrence!), OR (b) **Literal discrete real-sentence retrieval / selection** (`#136 C2a`). Decision escalated to user because (a) touches the "no token-level AR" design preference.
