---
title: '反模式与实证：3×4 分块波前 (W1) 与 2 波骨架-胶水 (W2) 仍发生块内双字词撕裂（「姓表主址」），及 25% 前缀遮蔽防 #092 坍缩验证
  (#142)'
description: '#142 0-CU MPS 3-arm LoRA poison-test (3234.5s, 17,642 real Arm 1 ZH
  beats, base #098 diff=0.0) falsifies both W1 3x4 Block-Wave (ZH CL RT 0.691) and
  W2 2-Wave Anchor-Glue (CL RT 0.691) vs W0 Scattered (0.696) & frozen #098 (0.756):
  under coarse z_god (CE ~2.30), even a 4-char parallel block tears 2-char Chinese
  words apart across adjacent simultaneously-committed slots (''姓表主址'', ''它的哈异'',
  ''在好障电影''). Positive reusable finding: 25% prefix-token dropout on #098 Simplex
  LoRA achieved 99.2% CondSwap_WinRate (zero #092 z_god posterior collapse), pointing
  directly to block_size=1 (1-char-per-step simplex commitment with prefix dropout)
  if intra-beat compound tearing is to be eliminated.'
date: '2026-12-31'
domain: architecture/phase4-left-brain-nat
---

## Context & 0-CU Controlled Poison-Test (`#142`, Apple Silicon MPS, `3234.5s` / `53m57s`, `0.00 CU`)

Controlled 3-arm LoRA experiment ([semi_parallel_broca_lora_v1.py](file:///Users/kael/workbench/HollyShit/model/semi_parallel_broca_lora_v1.py), [semi_parallel_lora_probe.py](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/semi_parallel_lora_probe.py), [test_semi_parallel_lora_probe.py](file:///Users/kael/workbench/HollyShit/tests/test_semi_parallel_lora_probe.py) `6/6 PASS` in `2.482s`, report [semi_parallel_lora_report.md](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/semi_parallel_lora_142/semi_parallel_lora_report.md)) training three isolated `LoRA(r=16, 2.21M)` adapters on frozen `#098` (`base_weights_max_abs_diff = 0.0`) over **`17,642` real Arm 1 (`callosum_full_u_indep4`) Chinese micro-beat predictions** (`1,200` steps, `bs=64`, `lr=3e-4`, evaluated on `1,934` held-out Chinese Val beats + `16` Chinese Val closed-loop turns + `3` Chinese showcase prompts).

## Empirical Scorecard (`S0` vs `W0` vs `W1` vs `W2`)

| Arm | `Train CE_Valid` | `Val Beat RT` / `BgF1` | `CondSwap_WinRate` | `ZH Val CL RT` | `CL SemR@1` | `TrainVCR` | `Verdict` |
|---|---:|---|---:|---:|---:|---:|---|
| `S0_Frozen098` | - | `0.756` / `0.046` | **`100.0%`** | **`0.756`** | `81.2%` | `2.2%` | Baseline |
| `W0_Scattered (4R)` | `3.469 -> 2.375` | `0.713` / `0.058` | **`97.7%`** | **`0.696`** | `87.5%` | `1.4%` | FAIL Gate 1 |
| `W1_BlockWave3x4 (3W)` | `3.588 -> 2.336` | `0.710` / `0.053` | **`99.2%`** | **`0.691`** | `87.5%` | `0.7%` | FAIL Gate 1 |
| `W2_AnchorGlue2W (2W)` | `3.664 -> 2.301` | `0.709` / `0.051` | **`99.2%`** | **`0.691`** | `81.2%` | `2.1%` | FAIL Gate 1 |

## Definitive Linguistic & Geometric Root-Cause Post-Mortem

1. **FALSIFIED — `block_size = 4` (`W1`) and `2-Wave Anchor-Glue` (`W2`) Still Tear 2-Character Chinese Compounds Apart Within a Single Parallel Wave**:
   - Under real Right-Brain `z_coarse` (`cos_to_GT = 0.506`), all three arms converged to `CE_Valid ≈ 2.30–2.37` (`exp(2.30) ≈ 10` plausible characters per slot).
   - Verbatim outputs caught the exact sub-word collision mechanism red-handed:
     - SQL Primary Key (`姓名 / 表格 / 主键 / 地址`): `W1` emitted **`姓表主址`** (`姓` at slot 0 + `表` at slot 1 + `主` at slot 2 + `址` at slot 3 — **all 4 characters inside one single 4-character parallel block!**), and `W2` emitted **`姓型表程格`**.
     - Hollywood Final Cut (`好莱坞 / 保障 / 电影`): `W1` emitted **`在好障电影`** (`好` + `障` torn from two 2-char words in adjacent parallel slots!).
     - Hash Table (`哈希 / 差异`): `W1` emitted **`它的哈异`** (`哈` + `异` torn in adjacent parallel slots!).
   - **Law**: Because modern Chinese words are 2–4 character compounds (`双字词`), **even `block_size = 4` (or `2`) commits adjacent character slots `[j, j+1]` simultaneously without slot `j+1` observing slot `j`'s sampled character**, causing intra-block compound tearing whenever `z_coarse` activates multiple topic words (`姓名`, `表格`, `主键`, `地址`).
2. **REUSABLE WIN — `25%` Prefix-Token Dropout Completely Cured `#092` Posterior Collapse (`CondSwap_WinRate = 99.2%`)**:
   - Unlike `#092`'s from-scratch 32-D causal AR (`RT = 0.581` posterior collapse), keeping `#098`'s probability-simplex canvas + `z_god` cross-attention + `25%` prefix dropout preserved **`99.2% CondSwap_WinRate`** (`margin +0.291`).
   - Implication: If intra-beat decoding steps down to **`block_size = 1` (`1` character committed per step left-to-right on `#098` simplex with prefix dropout)**, `姓` at slot `j` is observed before slot `j+1` chooses `名` (eliminating `姓表主址` / `哈异` / `好障`), while `#098` + prefix dropout prevents `#092` posterior collapse.
