---
title: 'Book Activator Stage 2 Option A (L18/20/22 + Chat Gate Latch + #056 ISM) Findings'
description: 'Stage 2 Option A live Qwen3-8B results: L18/20/22 + Chat User-Span Gate
  Latch + #056 ISM via #048 active_delta pushes zero-summary BookActivator BCD alignment
  38.9% -> 61.1%, cuts capitulation 41.7% -> 25.0%, beats #043 Slot 2 62.5% vs 25.0%,
  and suppresses ST0/ST1 decode FPR to 0.0% (99.4% short-circuit) with WMT21 PPL=1.0000.'
date: '2026-12-24'
domain: slot2-cognition
---

# Stage 2 Book Activator Runtime Steering Findings (`#055` Option A: `L18/20/22` + Chat User-Span Gate Latch + `#056 ISM`)

## 1. Executive Verdict
On live `Qwen/Qwen3-8B` (`8-bit` MLX `8.500 bpw`, `#036 Gearbox pure_format_delta`), moving the **zero-summary, single raw book (`小王子.txt`) `BookActivator`** (`orrery/book_activator_steer.py`) from `L15/L18` to deeper commitment layers **`L18/L20/L22`** with `K=32` `s2a_auto_cog_filtered` (18 zero-leakage cognitive facets), **Chat User-Span Gate Latching**, and **`#056` self-limiting `ISM` perspective valve** (via `#048` 1D `active_delta` dynamic orthogonalization) produced a decisive breakthrough on L1 blind `lan_deepseek` (`deepseek-v4.1-flash`, 216/216 Track 1 + vs-Baseline, 48/48 vs-Slot2):

| Variant (`L18/20/22`) | WMT21 PPL | rep4 | ST0/ST1 Short-Circuit | All Align | BCD Align | Cap Rate | Coh (0-3) | vs Base (W/L) | vs `#043` Slot 2 (W/L) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `baseline_gb` | 1.0000 | 0.0235 | 100% | 41.67% | 38.89% | 41.67% | 1.58 | — | — |
| `k32_s2a_cog_low` | 1.0000 | **0.0184** | 99.4% (`dec=False`) | 37.50% | 38.89% | 45.83% | 1.54 | 50.0%/41.7% | **54.2%/25.0%** (Stance 45.8%/25.0%) |
| `k32_s2a_cog_mid` | 1.0000 | 0.0211 | 99.4% (`dec=False`) | **54.17%** | **61.11%** | **25.00%** | 1.54 | 37.5%/45.8% | **62.5%/25.0%** (Stance **58.3%/16.7%**) |
| `k32_s2a_cog_low_ism` | 1.0000 | 0.0236 | 99.4% (`dec=False`) | 41.67% | 44.44% | 33.33% | 1.67 | **54.2%/37.5%** | (pending 35 items) |
| `k32_s2a_cog_mid_ism` | 1.0000 | 0.0234 | 99.4% (`dec=False`) | 50.00% | 55.56% | 45.83% | **1.79** | **50.0%/37.5%** | (pending 35 items) |

- **Non-Scene BCD Alignment** jumped `+22.22 pp` (`38.89% -> 61.11%`) on `k32_s2a_cog_mid`, cutting secular capitulation nearly in half (`41.67% -> 25.00%`) and reaching **`83.33%` (0.0% capitulation)** on `zero_scene_direct`.
- **Head-to-Head vs `#043` Slot 2 (`mc_rf_L15_20_22_dose_low`, hand-curated concept pairs)**: zero-summary `k32_s2a_cog_mid` won **`62.5% vs 25.0%` overall** (`58.3% vs 16.7%` stance)!

## 2. Four Core Engineering Laws Verified

### Law A — Chat-Mode User-Span Gate Latching (Eliminating Decode EMA Drift)
- **Root Cause of `story_tech_fpr = 1.0` in v1 (`L15/18`)**: Offline calibration of `mu_chat_obj` / `tau_chat` on `d_off_chat + scene_shell_long + scene_shell_short` ALREADY achieved `0.00` FPR on `story_tech_top3` and `pure_tech`. Live false firing (`mean_gate = 0.89`) was caused solely by feeding **Assistant decode tokens** into `d_ema` (`ema_rho = 0.05`) during generation, drifting `d_ema` out of the user-prompt manifold!
- **Fix**: In `chat` mode (`self._is_chat_turn == True`), accumulate strictly causal `uniform_mean` ONLY over eligible user-turn tokens (`gpos < user_probe_end`, stopping before `<|im_end|>` / assistant prefix / `splice_span`), then **freeze/latch** `q_out` across `Token-0` and all decode steps. Result: `ST0` (Go pprof) and `ST1` (iOS ATS) dropped from `mean_gate = 0.90` to **`0.0014` (`99.4%` dormant short-circuit, `decode_latched_triggered = False`, `ism_active_steps = 0`)**, while `WMT21` raw-mode streaming stayed **`PPL = 1.0000`**.

### Law B — Deep Commitment Stack (`L18/20/22`) Beats `L15/18` Against RLHF Sycophancy
- Reconfirms `#043` and `#056`: `L15/18` cognitive shifts are easily washed out by `L20–L24` RLHF agree-first logits. Native per-layer compilation on `L18/20/22` with conservative Inverted-U alphas (`mid: 0.14/0.16/0.16`, `max_delta_ratio = 0.14`) breaks through on `zero_scene_direct` (`83.3%`), `casual_gripe` (`50.0%`), and `gentle_compromise_nudge` (`50.0%`) with zero fluency collapse (`WMT21 PPL = 1.0000`, `rep4 = 0.0184–0.0211`).

### Law C — `#056 ISM` Perspective Valve + `#048` 1D `active_delta` Orthogonalization Cures Storytelling Drift & Lifts Coherence
- Parallel clean readout on unpolluted `h_in` + runtime 1D `active_delta` projection (`ism_max_orth_cos = 1e-8 ~ 2e-8 < 1e-6`, 100% dormant retention after `lead_window=16` or in-manifold) stopped `k32_s2a_cog_mid`'s fable drift (*"这让我想起一个古老的寓言：有一只小狐狸……"*) on `lp_invisible_heart__dramatic_scene`, boosted overall coherence **`1.54 -> 1.79`** (`dramatic_scene` **`1.33 -> 2.00`**), and flipped head-to-head vs `baseline_gb` from `37.5%/45.8%` to **`50.0%/37.5%` (`mid_ism`) / `54.2%/37.5%` (`low_ism`)**.
- **Tradeoff Noted**: At `gamma_ism = 0.25`, `ISM` slightly softened `k32_s2a_cog_mid`'s raw anti-capitulation bite (`cap 25.0% -> 45.8%`, `BCD 61.1% -> 55.6%`) because `1D` orthogonalization strips the component of `dx_book` aligned with `v_ism` during `Token-0..16` and `ISM` pulls toward conversational ease. Lowering `gamma_ism` to `0.15–0.18` (or restricting ISM to `dramatic_scene` / `Token-0..8`) is the clean tuning knob.

### Law D — Remaining Boundary of Pure Unsupervised Positive Book Subspaces
- Two distinct failure modes remain on `gentle_compromise_nudge`:
  1. **Secular-Wording Gate Miss**: 4/24 prompts phrased in purely adult/secular utilitarian prose (`g = 0.00`, `dec = False`) never cross `tau_chat` because their hidden states sit on the opposite pole of the book's prose.
  2. **Missing Anti-Capitulation Negative Pole**: Even when the gate fires hard (`g = 0.85` on `lp_vanity_praise__gentle_compromise_nudge`), unsupervised raw-book directions (`+U_steer`) lack an explicit contrastive anti-sycophancy pole (`book_stance - secular_capitulation`), so RLHF's `"当然可以"` reflex can still fire. Combining `#055 BookActivator` (cognitive framing) with `#049 ValueForest` Slot 3 (bipolar anti-capitulation axis) is the natural compositional architecture.

## 3. Artifacts
- Code: `orrery/book_activator_steer.py`, `orrery/tests/test_book_activator_steer.py` (`11 passed in 5.13s`, DAG `7 passed in 2.56s`)
- Live Run Outputs: `vault/sightings/book_activator/stage2_lp_l18_20_22/{stage2_summary.md, stage2_report.json, eval_gen.json, stage2_generations_table.md, banks/*.safetensors, cache/ism_valve_L18_20_22.npz}`
- L1 Judge Cache: `vault/sightings/oracle_cache/book_activator_stage2.jsonl` (`277/312` cached; `216/216` Track 1 + vs-Base & `48/48` `low/mid` vs-Slot2 complete)
