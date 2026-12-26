---
title: Phase 4 v4.6 EN Polish (6k -> 10k) Plateau Verification (#130)
description: 'Phase 4 v4.6 en_only polish (6k->10k, T4, ~4.82 CU burn) confirms plateau
  at chrF~0.50/RT~0.915/OrderRet~0.79: en_k128 Repeat halved (0.074->0.038) & OmniLex
  98.12%, en_k1024 Repeat drifted (0.048->0.064). Stop training v4.6 and proceed to
  #121.'
date: '2026-12-26'
---

## Summary
Ran 4,000 steps of `--train_stage en_only` continuation (`c4264f9`, `--init_adapters` from `#128` `step=6000` fp32 safetensors, `lr_en_heads=1e-4`, `lr_lora=7e-5`, `warmup=150`, `stutter_weight=20.0`, `en_coarse_prob=0.55`, `max_train_rows=300k`, `BS=32x2`) on Tesla T4 (`1.32 CU/hr`, `steady=3.05 s/step`, `peak VRAM=3.20 GiB`, `peak RAM=4.06 GiB`, `3.65 hr` ≈ **`4.82 CU`** runtime burn; auto-stopped `0.00/hr`, `0 active`).
*Billing anomaly noted for user*: `catclever` balance moved `3325.28 -> 2499.34 CU` (`-825.94 CU` during `06:51Z-10:19Z` while only 1 T4 was active — likely an expiring CU grant rollover, NOT training burn).

## Trajectory (`+0 -> +4000`, eff EN `6k -> 10k`)
| Step (eff) | Pass | `en_k1024` (`V / O / RT / Sem / LenS / chrF / Ord / BiF1 / Rep / Omit`) | `en_k128` (`V / O / RT / Sem / chrF / Ord / BiF1 / Rep / Omit`) | `G5 Ent` | `G6 nz` |
|---|---|---|---|---|---|
| `+0 (6k)` | **11/11** | `90.86% / 96.35% / 0.9146 / 0.9099 / 0.685 / 0.4972 / 0.7839 / 0.3140 / 0.0477 / 0.4423` | `89.08% / 97.84% / 0.8911 / 0.9009 / 0.4359 / 0.7308 / 0.2182 / 0.0741 / 0.5213` | `0.7692` | `99.04%` |
| `+1k (7k)` | **11/11** | `88.60% / 96.84% / 0.9048 / 0.8829 / 0.757 / 0.4908 / 0.7928 / 0.3277 / 0.0489 / 0.4556` | `88.53% / 96.59% / 0.8909 / 0.8468 / 0.4272 / 0.7486 / 0.2004 / 0.0557 / 0.5061` | `0.6923` | `99.04%` |
| `+2k (8k)` | 10/11 | `89.20% / 98.06% / 0.9093 / 0.9099 / 0.721 / 0.4881 / 0.7685 / 0.3130 / 0.0585 / 0.4556` | `88.48% / 96.53% / 0.8888 / 0.8649 / 0.4386 / 0.7302 / 0.2149 / 0.0779 / 0.5076` | `0.7692` | `99.04%` |
| `+3k (9k)` | 10/11 | `89.98% / 97.81% / 0.9159 / 0.9279 / 0.703 / 0.5030 / 0.7913 / 0.3189 / 0.0541 / 0.4367` | `88.71% / 98.08% / 0.8926 / 0.8739 / 0.4473 / 0.7343 / 0.2333 / 0.0646 / 0.5055` | `0.7692` | `99.04%` |
| `+4k (10k)` | 10/11 | `88.36% / 97.55% / 0.9115 / 0.9009 / 0.676 / 0.5028 / 0.7910 / 0.3181 / 0.0637 / 0.4502` | `89.40% / 98.12% / 0.8859 / 0.8378 / 0.4264 / 0.7568 / 0.2014 / 0.0384 / 0.5143` | `0.7692` | `99.04%` |

## Verdict (Plateau Confirmed — Do Not Spend More CU on v4.6)
- EN cartridge has clearly plateaued at `chrF ~0.50`, `RT_cos ~0.915`, `OrderRet ~0.79`, `OmniLex ~97.6-98.1%`, `WordOmit ~0.44-0.45`.
- Polish trade-off: `en_k128` repeat rate halved (`0.0741 -> 0.0384`) and `OmniLex` hit `98.12%`, while `en_k1024` repeat rate drifted (`0.0477 -> 0.0637`, case-insensitive `GCD`/`gcd` & `DNA`/`dna` repeats on symbol/acronym beats).
- For `#121` (Phase 5 `v6.3` Right Brain A2): recommend `#128` (`p4_v46_cartridge_left_brain`, **11/11** on `seed=130`) as primary baseline, or compare `#130` (`p4_v46_en_polish_10k`) on `k=128` free-gen. Further gains on rare nouns / omission / fluency require `#129` (`z_god` upgrade), not more Left-Brain steps.
- Drive dir: `gdrive_catclever:hollyshit/checkpoints/p4_v46_en_polish_10k/` (`DONE`, `bf16` `85.3 MB`, `fp32` `170.5 MB`).
