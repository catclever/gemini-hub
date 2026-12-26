---
title: Phase 4 v4.6 Frozen-#098 + 16k EN BPE Cartridge 6k T4 Graduation (#128)
description: 'Phase 4 v4.6 frozen-#098 + mountable 16k EN BPE cartridge 6k T4 run
  (14.48 CU, 10/11 gates): zh_exact bit-exact, EN EnValid 89.35% (+27.75pp vs v4.5),
  OmniLex 96.7%, RT 0.9165, SemR@1 0.9369, chrF 0.497, OrderRet 0.793, BiF1 0.324,
  EnEntRec 0.769, noisy lang gate 99.36%.'
date: '2026-12-26'
---

## Summary
Completed full 6,000-step `Phase 4 v4.6` training on Tesla T4 (`1.32 CU/hr`, FP32 guarded by `_has_native_bf16` CC>=8.0 fix `be24360`) with frozen `#098` (`64.5M`), mountable `p15_cartridge_omni16k` (`HF vocab=16,384`, `16,383` pieces + `1,070` passthrough + `5` specials = `V_en=17,458`), separate `coarse_lora` (`2.21M`, coarse-only), and noisy-augmented `LangGateV46`. Total `#128` cost incl. 16k build, 200-step smoke, Run 1 eviction, and Run 2 6k completion: **14.48 CU** (`3339.78 -> 3325.30 CU`, stopped cleanly at `0.00/hr`, `0 active`).

## Full-Omni 16k Cartridge (`gdrive_catclever:hollyshit/data/p15_cartridge_omni16k/`)
- Built from `1,072,247` omni rows (`311,656` EN train turns / `1,544,804` beats, `135` val-dup dropped) in `125.7s`.
- `val_omni_en` (7,063 beats): `coverage=100%`, `atomic_1piece=94.51%`, `slots p50/p95=7/12`, `<=12: 95.57%`, `<=16: 98.16%`, `encodable=99.45%`, `roundtrip_exact=100%`.
- `val_50k_en` (271 beats): `atomic_1piece=93.72%`, `<=16: 99.26%`, `encodable=99.26%`, `roundtrip_exact=100%`.
- Prior per-word logp: `natural=-4.519 > repeated=-7.267 > shuffled=-8.220`.

## 6-Gate Trajectory (`0 -> 6000`, `BS=32x2`, `max_train_rows=300k`, `steady=5.11 s/step`, `peak VRAM=3.17 GiB`, `peak RAM=5.56 GiB`)
| Step | Pass | G1 `zh_exact` | G2 `k128 / k64 / v6tf` | G3 `en_k1024 (V / O / RT / Sem / LenS)` | G3 `en_k128 (V / O / RT / Sem)` | G4 `k1024 (chrF / Ord / BiF1 / Rep / Omit)` | G5 `EnEntRec` | G6 `nz / fp` |
|---|---|---|---|---|---|---|---|---|
| 0 | 6/11 | `True` / `0.9762` / `0.7282` | `0.8885 / 0.7937 / 0.6994` | `97.97% / 92.86% / 0.6163 / 0.1712 / 5.153` | `96.85% / 90.70% / 0.6449 / 0.1712` | `0.0591 / 0.3348 / 0.0135 / 0.1096 / 0.8780` | `0.4615 (6/13)` | `45.02% / 58.5%` |
| 2000 | 10/11 | `True` / `0.9762` / `0.7282` | `0.8858 / 0.8121 / 0.6956` | `86.05% / 95.24% / 0.9032 / 0.9009 / 0.910` | `87.30% / 96.90% / 0.8869 / 0.8559` | `0.4360 / 0.7905 / 0.2128 / 0.0341 / 0.5232` | `0.7692 (10/13)` | `98.71% / 0.5%` |
| 4000 | 10/11 | `True` / `0.9762` / `0.7282` | `0.8806 / 0.8140 / 0.6973` | `88.45% / 96.53% / 0.9168 / 0.9189 / 0.730` | `91.53% / 97.90% / 0.8880 / 0.8468` | `0.4850 / 0.7689 / 0.2730 / 0.0336 / 0.4605` | `0.8462 (11/13)` | `99.04% / 0.5%` |
| 6000 | **10/11** | **`True` / `0.9762` / `0.7282`** | `0.8861 / 0.8168 / 0.6969` | **`89.35% / 96.70% / 0.9165 / 0.9369 / 0.676`** | **`88.66% / 97.57% / 0.8940 / 0.8829`** | **`0.4971 / 0.7932 / 0.3241 / 0.0334 / 0.4407`** | **`0.7692 (10/13)`** | **`99.36% / 0.5%`** |

## Key Engineering Lessons & Open Caveats
- **Turing BF16 Emulation Trap (`be24360`)**: PyTorch `2.14+` `torch.cuda.is_bf16_supported()` defaults to `including_emulation=True`, returning `True` on Turing CC `7.5` (T4). Always gate BF16 autocast on `CC >= 8.0` and `including_emulation=False`.
- **Save-Before-Eval Guard (`2f404a9`)**: Run 1 was evicted ~1.5 min into `eval_step_001000` before `save_every=500` ran, losing steps `501-1000`. Always save `resume_latest.pt` BEFORE running periodic eval.
- **`g2_zh_coarse_rt_not_worse` (`-0.0024` vs Step-0 `#098` `0.8885`, tol `0.002`)**: `coarse_lora` lifted `k=64` by `+0.0231` (`0.7937 -> 0.8168`, peak `0.8225@5k`) while leaving `k=128` `0.0024` below pure `#098`. Because `coarse_lora` is pluggable, route `k=128 -> pure #098 (0.8885)` and `k=64 -> coarse_lora (0.8168)` for zero-cost 11/11 parity.
- **Qualitative EN Reality Check**: Short common clauses match exactly (`"1. Define your goals:"`, `"1. Set clear goals:"`, `"sequence:"`; mixed ZH+EN batch all exact). Rare multi-piece proper nouns (`"Nueva Vizcaya." -> "Newozvar."`) and math/symbol beats (`"GCD (108, 36),"` -> `"GCD with 0 and GCD GCD (310,6),"`) still omit/repeat words (`en_k128 WordRepeat=0.0698`, `WordOmit=0.44 k1024 / 0.52 k128`).
- **Artifacts**: `gdrive_catclever:hollyshit/checkpoints/p4_v46_cartridge_left_brain/` (`phase4_v46_cartridge_adapters_bf16.safetensors` `85.3 MB`, `fp32` `170.5 MB`, `resume_latest.pt` `198.4 MB`, `eval_step_000000..006000.{json,md}`, `phase4_v46_report.{json,md}`).
