---
title: Step 0.75 本地探针实测：BPE 子词卡带完胜整词且 z_god 线性语言门达 99.81% (#124)
description: 'Step 0.75 0-CU MPS probe (#124, 14.82s) BOTH GATES PASS: (1) Alphabetic
  BPE 8k/16k crushes raw whole-word 16k on 7,063 omni Val EN beats — 100% coverage,
  0.0% letter fallback (eliminating #120 path), 87.0%/91.0% atomic 1-piece words,
  p50/p95=7/13-14 slots, <=16 slots 97.11%/97.17% [96.7,97.6] vs WW_raw_16k 90.02%
  (and beats Unigram 69.9% atomicity). (2) Beat z_god linear language gate hits 99.81%
  [99.56,100.0] on BOTH clean_k1024 and coarse_k128 (ZH 99.62%, EN 100.0%), and 97.56%
  even under un-augmented cos=0.65 noise (train with noisy augmentation + z_macro
  in prod). Ready for frozen-#098 + pluggable BPE English Cartridge + Coarse LoRA
  implementation.'
date: '2026-12-25'
---

# Step 0.75 Local 0-CU Probe: Subword BPE vs Raw Whole-Word & Beat `z_god` Language Gate (`#124`)

## 1. Execution & Provenance
- **Task**: `#124` (`probe_p15_step075_bpe_vs_ww_and_lang_gate_124`), local Apple Silicon MPS (`0 CU`, `14.82s`).
- **Artifacts**: `scratch/probe_p15_step075_bpe_and_lang_gate.py`, `scratch/probe_p15_out/probe_p15_step075_results.json`.
- **Train Pool (Zero Val Leakage, Zero `web2` Filter)**: `15,614` English Train turns (`16,808` clean lowercase alphabetic words after rejecting `^(.)\1{2,}$` and `len > 24`).
- **Val Pools**: `val_omni_en` (`7,063` beats) + `val_50k_en` (`271` beats); Part 2 Language Gate Val: `800` `PURE_ZH` + `800` `PURE_EN` + `121` `MIXED`.

## 2. Part 1 — Subword (`BPE / Unigram`) vs Raw Whole-Word (`val_omni_en`, `N=7,063` Beats, 95% Bootstrap CIs)
*(Digits `0-9`, punctuation, and Chinese stay 100% char-level; factorized `[lead_space, {lower, Title, UPPER}]` absorbs leading space on piece 0.)*

| Scheme | Vocab Size | Subword Cov% | Atomic 1-Piece% | Letter-FB% | Slots `p50 / p95 / p99` | `<=12` Slots% | **`<=16` Slots% [95% CI]** | `50k` `<=16`% |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| `WW_raw_8k` | 8,192 | `89.91%` | `89.91%` | `10.09%` | `8 / 22 / 29` | `69.96%` | `85.50%` `[84.7,86.3]` | `91.51%` |
| `WW_raw_16k` | 16,384 | `93.46%` | `93.46%` | `6.54%` | `8 / 20 / 28` | `78.28%` | `90.02%` `[89.3,90.7]` | `94.46%` |
| **`BPE_8k`** | **8,192** | **`100.0%`** | **`87.04%`** | **`0.0%`** | **`7 / 14 / 21`** | **`92.95%`** | **`97.11%` `[96.7,97.5]`** | **`97.05%`** |
| **`BPE_16k`** | **12,464** *(16k on full omni)* | **`100.0%`** | **`90.97%`** | **`0.0%`** | **`7 / 13 / 21`** | **`93.53%`** | **`97.17%` `[96.7,97.6]`** | **`97.42%`** |
| `Unigram_8k` | 8,192 | `100.0%` | `69.51%` | `0.0%` | `8 / 15 / 24` | `89.69%` | `96.56%` `[96.1,97.0]` | `96.68%` |
| `Unigram_16k` | 8,489 | `100.0%` | `69.92%` | `0.0%` | `8 / 15 / 24` | `90.02%` | `96.67%` `[96.2,97.1]` | `96.68%` |

- **Qualitative `BPE_16k` Splits**: `goals -> ['goals']`, `countries -> ['countries']`, `following -> ['following']`, `created -> ['created']`, `microarchitecture -> ['micro', 'architecture']`, `antigravity -> ['anti', 'gravity']`, `unaspirated -> ['un', 'aspirated']`.
- **Gate 1 Verdict**: **PASS (Pick Alphabetic BPE `8k–16k` Cartridge)** — `0.0%` letter fallback (completely eliminates `#120` 36-letter fallback path), beats `WW_raw_16k` by `+7.15pp` on `<=16` slots and `+15.25pp` on `<=12` slots, and beats Unigram by `+21pp` on 1-piece atomicity.

## 3. Part 2 — Beat `z_god` Linear Language Gate (`PURE_ZH=800`, `PURE_EN=800`, `MIXED=121`)

| Eval Condition | Binary Pure Acc [95% CI] | `ZH` Acc | `EN` Acc | `MIX -> EN`% | 3-Class Acc [95% CI] | 3-Class `ZH / EN / MIX` |
|---|---:|---:|---:|---:|---:|---|
| **`clean_k1024`** | **`99.81%` `[99.56, 100.0]`** | **`99.62%`** | **`100.0%`** | `33.88%` | `98.78%` `[98.3,99.3]` | `98.8% / 99.5% / 94.2%` |
| **`coarse_k128`** | **`99.81%` `[99.56, 100.0]`** | **`99.62%`** | **`100.0%`** | `38.02%` | `97.39%` `[96.6,98.1]` | `97.4% / 99.5% / 83.5%` |
| `noisy_coarse_cos065` *(un-augmented train)* | `97.56%` `[96.75, 98.31]` | `98.62%` | `96.50%` | `34.71%` | `85.82%` `[84.1,87.3]` | `85.6% / 87.3% / 77.7%` |

- **Gate 2 Verdict**: **PASS** (`99.81%` on both `clean_k1024` and `coarse_k128`, clearing `>= 99%`!).
- **Engineering Notes**:
  1. Route EN BPE Cartridge strictly via binary gate (`PURE_EN` -> EN BPE Cartridge; `PURE_ZH` + Chinese-dominant `MIXED` with embedded acronyms like `AAPL` -> frozen `#098` + `ExactSpanPointerSimplex`).
  2. Train the production linear language gate WITH noisy coarse augmentation (`cos ~ 0.65`) + optional `z_macro` fusion to lift the noisy-coarse regime from `97.56%` toward `99%+`.
