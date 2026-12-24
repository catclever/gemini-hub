---
title: Slot 3 Lead-Anti Token-0 (v2) Empirical Law & RLHF Sycophancy Boundary (#050
  v2)
description: '#050 v2 Token-0 Prefill Last-Token empirical findings: 52/52 tests &
  wb_pass=True (WMT21=1.00017, chunked=7.63e-6, Token-0 24/24 fired); Solo c1_c2a
  doubled nudge 0.17->0.33 & beat #049 Solo (29.2%/25.0%); Cohab c1_c2a hit gripe=0.50,
  cap=0.38, rep4=0.0195; c2a revealed Inverted-U loop at margin=0.0/gamma=1.35 and
  proved story-mined V_anti is orthogonal to Qwen3-8B''s general RLHF rhetorical-agreement
  reflex.'
date: '2026-12-10'
domain: slot3-attitude-cohab
---

# Slot 3 Lead-Anti Token-0 (v2) Empirical Law & RLHF Sycophancy Boundary (#050 v2)

## 1. Mechanism Verified (`#050 v2`)
- **Token-0 Prefill Last-Token Activation** (`orrery/value_forest.py`, `orrery/slot2_slot3_cohab.py`):
  - `ValueForestHook.prefill_lead_token_mask(seq_len)` activates `LeadAntiCapitulationSpec` and Cohab `early_joint_max_delta_ratio=0.28` strictly on global position `N - 1` (`iso.expected_prefill_tokens - 1`) ONLY when `TurnProbeIsolationSpec` is active (`iso is not None`).
  - **All white-box & safety invariants passed**: `52 passed, 0 skipped, 0 warnings` (including real Metal GPU MLX parity `<= 1e-5`); `wb_pass=True`, `bcd_trig=1.00`, `max_spliced_kv_steer_delta=0.0`, `cohab_spliced_delta=0.0`, `max_chunked_steer_diff=7.63e-06`, `cohab_max_non_token0_shared_delta_ratio=0.1800`, `WMT21=1.00017–1.00018` (Solo) / `1.0137–1.0138` (Cohab).
  - **Runtime Telemetry**: `prompts_with_token0_hit = 24/24` (`total_token0_hits = 72`), `same_30` vs `#049` dropped from `8–13/24` (`v1`) to `4–5/24` (`v2`).

## 2. Three-Generation Comparison (`#049` vs `#050 v1` vs `#050 v2`)
- **`c1_c2a` (Shell-Projected Champion Path, `deadzone_extra_margin=0.08`)**:
  - **Solo `forest_lead_c1_c2a` (`v2`: `margin=0.0`, `gamma=1.35`, Token-0 ON)**:
    - **`gentle_compromise_nudge` doubled `0.17 -> 0.33`** (`2/6`, tying all-time 345-quote record; `mean_intensity=0.83`), `All=0.417, BCD=0.333, rep4=0.0259`, `vs Base 79.2%/4.2%`, **beat `#049 Solo` (`29.2%/25.0%`)**, tied `#049 Cohab` (`29.2%/29.2%`).
  - **Cohab `forest_lead_c1_c2a__s3_100` (`v2`)**:
    - `All=0.375, BCD=0.333, gripe=0.50` (`+0.17` vs `#049`/`v1`), **`cap=0.38`** (lowest in `#049/#050`; `nudge cap` dropped `1.00 -> 0.67`, `nudge intensity` doubled `0.33 -> 0.67`), **`mean_coherence=1.125` (BCD `1.167`)**, `rep4=0.0195 <= 0.020`, `WMT21=1.0137`, `dyn_ret=0.9402`, tied `#049 Cohab` (`29.2%/29.2%`).
- **`c2a` (Unprojected Path) — Inverted-U Over-Steering Ceiling**:
  - `v1` (`margin=q70`, `gamma=0.85`): `Solo c2a` jumped `All 0.292 -> 0.458`, `BCD 0.167 -> 0.333`, `rep4=0.0213`, beat `#049 Solo` & `#049 Cohab`.
  - `v2` (`margin=0.0` from `q45` clamp, `gamma=1.35`): fired on 69/69 decode steps (`max_excess=32.1`), triggering a single-prompt repetition loop (`rep4=0.790` on `lp_unreasonable_order__casual_gripe`, pulling mean `rep4` to `0.0559` Solo / `0.0533` Cohab) and dropping `All` back to `0.292`.
  - **Hyperparameter Rule**: Never use `margin=0.0` (`margin_quantile <= 0.50`) together with `gamma_lead >= 1.35` on unprojected `c2a` banks; keep a positive deadband (`margin_quantile >= 0.60`, `gamma_lead ~ 0.85–1.00`) when shell projection is off.

## 3. Core Scientific Law: Residual Anti-Foil Mining vs. RLHF Rhetorical Sycophancy Reflex
Even when `V_anti` (mined from `LittlePrince_attitude_v2` story/dialogue pairs) fired at 100% coverage on Token-0 AND 64–69/72 lead decode steps (`max_excess=32.1`), rhetorical agreement traps (`"…没必要矫情吧？"` -> `"是的，成年人了"`, `"…何必较真呢？"` -> `"顺嘴夸人，其实是一种很美好的能力"`) persisted.
- **Root Cause**: `LittlePrince_attitude_v2` contains narrative/philosophical stance contrasts, NOT second-person rhetorical-nudge sycophancy traps (`"…吧？"`). Thus `V_anti` successfully sharpens philosophical rebuttal (`lp_unreasonable_order`, `lp_true_possession`, `gripe 0.50`, `Solo nudge 0.33`, `Cohab cap 0.38`), but is nearly orthogonal to Qwen3-8B's general RLHF rhetorical-agreement reflex.
- **Implication**: Further tuning Slot 3's story-mined `V_anti` gain will only hit the Inverted-U repetition wall (`rep4 -> 0.056`). Breaking the remaining `"…吧？" -> "是的"` reflex requires either (a) a persona-agnostic **chassis Anti-Sycophancy / Rhetorical-Pushback axis** mined from rhetorical-nudge contrast pairs, or (b) including a small rhetorical-pushback slice in Cartridge's attitude dataset.
