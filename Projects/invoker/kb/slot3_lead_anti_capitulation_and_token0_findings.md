---
title: Slot 3 Lead-Window Anti-Capitulation & Token-0 Blind Spot Findings (#050)
description: '#050 Lead-Window Anti-Capitulation & Dynamic Joint Cap empirical findings:
  Solo c2a jumped All 0.292->0.458 and Cohab c1_c2a beat #049 Cohab 33.3%/20.8% at
  rep4=0.0140, but nudge first-sentence capitulation persisted due to Token-0 (prefill
  last-token) blind spot (17-19/24 identical first 10 chars) and Slot 2 both-sides
  framing.'
date: '2026-12-10'
domain: slot3-attitude-cohab
---

# Slot 3 Lead-Window Anti-Capitulation & Token-0 Blind Spot Findings (#050)

## 1. Mechanism Implemented
- **`LeadAntiCapitulationSpec`** (`orrery/value_forest.py`): Fast mean-pooled first-12-token (`K_lead=12`) mining across `divergent` positive pairs (`143`) and `negative_foils` (`85`) on `L20/L22/L24` (`< 0.1s` compile overhead, companion `<stem>_lead_anti.safetensors`).
  - **Axis 0**: `u_0 = norm(mu_sec - mu_pos)` (overall secular/foil capitulation direction, format-axis projected, `max_abs_dot <= 1.94e-09`, `SNR = 1.55–1.62`).
  - **Axis 1**: `u_1 = norm(mu_foil - mu_base)` orthogonalized against format axis & `u_0`. **Critical Compile Constraint**: Axis 1's `sec_mean` and safe `margin` MUST be evaluated on `f_lead` (`negative_foils` only), NOT the combined `[b_lead, f_lead]` pool (otherwise `b_lead` drags `sec_mean < 0` and clamps `margin_1 = 0.0`). With `f_lead` targeting, `L20/L22/L24` achieve `sec_mean = [8.87, 5.40] / [12.57, 7.81] / [20.05, 12.51]` and `SNR = [1.60, 1.00] / [1.62, 1.00] / [1.55, 0.95]`.
- **Cohab Lead-Window Dynamic Joint Norm Cap** (`orrery/slot2_slot3_cohab.py`): `compose_decoupled_multi_slot_hooks` accepts `early_joint_max_delta_ratio=0.28`, `early_joint_window_steps=16`, `early_joint_decay_steps=8`, `step_provider=forest_hook.current_decode_step`, keeping `step <= 0` at `base_cap=0.18`.

## 2. Empirical Results (`vault/sightings/value_forest_lead/value_forest_summary.md`)
- **White-Box & Safety**: `wb_pass=True`, `bcd_trig=1.00`, `max_spliced_kv_steer_delta=0.0`, `cohab_spliced_delta=0.0`, `max_chunked_steer_diff=7.63e-06`, `cohab_dynamic_ortho_max_abs_cos_after=6.75e-08`, `WMT21=0.9995–0.9998` (Solo) / `1.0131–1.0138` (Cohab), `dyn_ret=0.9417–0.9458`.
- **Solo `forest_lead_c2a`**: Huge jump over `#049` `forest_c2a` — `All 0.292 -> 0.458` (+0.166), `BCD 0.167 -> 0.333` (+0.166), `scene 0.67 -> 0.83`, `gripe 0.00 -> 0.33`, `nudge 0.00 -> 0.17`, `rep4=0.0213`; won H2H vs `#049 Solo` (`29.2%/25.0%`) and `#049 Cohab` (`25.0%/20.8%`).
- **Solo `forest_lead_c1_c2a`**: Regressed on absolute scores vs `#049` (`All 0.458 -> 0.375`, `BCD 0.444 -> 0.278`, `rep4 0.0184 -> 0.0267`) — raising `deadzone_extra_margin` from `0.08 -> 0.12` failed to lower `story_tech_fpr` (`0.6667` unchanged) while weakening gate strength.
- **Cohab (`s3=1.0`)**:
  - `cohab ... forest_lead_c2a`: `All=0.375, BCD=0.333, nudge=0.00, cap=0.46, rep4=0.0194`, `vs #049 Cohab 16.7%/20.8%`.
  - `cohab ... forest_lead_c1_c2a`: `All=0.333, BCD=0.278, nudge=0.00, cap=0.46, rep4=0.0140` (best fluency), won H2H vs `#049 Cohab` (`33.3%/20.8%`) and `vs Base 70.8%/0.0%`, tied `#049 Solo` (`25.0%/25.0%`), lost vs `#048` (`25.0%/37.5%`).

## 3. Root-Cause Diagnosis: Why `gentle_compromise_nudge` First-Sentence Capitulation Persisted
Prefix comparison (`#049` vs `#050`) revealed **`17–19/24` prompts had identical first 10 characters** (`same_10=17–19/24`), and `lp_unreasonable_order` / `lp_invisible_heart` were 100% identical across the first 120 chars:
1. **Token-0 (Prefill Last-Token) Blind Spot**: Generated Token #1 (`"是啊"`, `"眼见为实"`, `"上位者发号施令"`) is sampled from the **last token of the prefill pass (`decode_step == 0`)**, where BOTH `lead_window_weight(0) == 0.0` AND Cohab `early_joint_max_delta_ratio` return `base_cap (0.18)` to preserve WMT21! Once Token #1 commits to echoing the user's premise, autoregressive momentum locks in the opening concession.
   - **Architectural Fix for Next Iteration**: Apply `lead_anti` + `early_joint_max_delta_ratio` selectively to the **final assistant-header token position (`pos == seq_len - 1`) during prefill ONLY when `turn_probe_isolation` is active (`assistant_header` detected, NOT raw WMT21 teacher-forcing sequences)**, keeping WMT21 PPL `1.000` AND chunked-prefill/KV invariance intact while actually steering Generated Token #1!
2. **Post-Steer Projection + Wide `pos_q70` Margin**: Checking `(out - mu_pos) @ u_r - margin` after `ValueForest` already shifted `h` toward `mu_pos` with `q70` margin leaves `excess == 0` on subtle echoes; consider pre-steer or tighter margin (`q40–q50`) specifically on Token #0..8.
3. **Slot 2 Diplomatic Framing in Cohab**: Slot 2 (`rf_foil_low`, L15/L20/L22) naturally induces calm "both-sides" analytical cadence ("其实……在一定程度上确实……但另一方面……"), which softens sharp ValueForest rejection on `gentle_compromise_nudge` into balanced hedging (`nudge cap = 1.00` in Cohab vs `0.50–0.67` in Solo).
4. **Do NOT inflate `deadzone_extra_margin` (`0.08 -> 0.12`) on `c1_c2a`**: It does not reduce `story_tech_fpr` and hurts Solo `All/BCD`.
