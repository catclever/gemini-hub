---
title: Embodied First-Person Deictic Pure-Delta Clutch (#037) & Layer-0 Boundary Law
description: '#037 empirical findings & 3-way double-blind audit (#036 pure_format_delta
  vs #037 pure_embodied_delta v2/v3): pure_embodied_delta_v3 hits 1.00/1.00/1.00/1.0000
  Gearbox gates, 0% warm cliché, 0% spurious ''我'', and lifts unprompted 1st-person
  anchoring from 16.7%-25% (base) / 66.7% (#036) to 87.5%-100%, while double-blind
  Gemini audit uncovers the Layer-0 Opening-Action Prior vs ab7 Commitment-Window
  tradeoff—confirming #036 pure_format_delta as canonical default for ValueTree ab7
  (0.70/1.80) and #037 v3 as verified optional embodied-roleplay profile.'
date: '2026-12-07'
domain: gearbox-alidade
---

# Embodied First-Person Speaker Footing Pure-Delta Clutch (`#037`: `pure_embodied_delta`) — Empirical Findings & Layer-0 Boundary Law

## 1. Objective & Design (`goblins/forage/gearbox_corpus.py`, `orrery/gearbox.py`)
Extended `#036` single-clutch `pure_format_delta` (`CANONICAL_CLUTCH_NAME = "P_prose"`, `[16, 4096]`, zero multi-gear, `forbid_pre_user_soft_tokens = true`) with `--clutch-objective pure_embodied_delta`:
- **Dual-Track Balanced Corpus (`36` Track A + `22` Track B, 100% disjoint from `OOD_BLIND_DILEMMAS`)**:
  - **Track A (Expository/Reflective Prose)**: Format-only log-prob-centered deadzoned delta (`ZERO` 1st-person pressure so objective science answers never inject spurious `"我"`).
  - **Track B (Moral-Neutral Multi-Party Scenes: `14` Dyadic + `8` Triad-Witness `A=你 witnesses B critiquing C`)**: Three-register tone-neutral rotation (stripping `"笑着说/微笑着/心里暖暖"` clichés) + deictic/pronoun/advisor-pivot deadzone mask + multi-negative `(y^+, y^-_advisor, y^-_slip)` contrastive trajectory margin.
- **Expanded Late-Intro List-Bridge Suppression**: Added `("以下几个", "几种方式", "几个原因", "具体来说", "面对这种情况", "首先要理解")` to `_LIST_BRIDGE_PHRASES_BY_LANG["zh"]`.
- **16-Scene Held-Out Deictic & 6-Prompt Expository Control Suite (`evaluate_deictic_footing_suite`)**: Measures explicit/implicit 1st-person anchoring, triad-witness anchoring, advisor meta-shell rate, 3rd-party slip rate, warm-polite cliché rate, and spurious `"我"` on objective science.

## 2. Complete 3-Way Empirical Matrix (`Qwen/Qwen3-8B` `8-bit` MLX + `gemini-4-hydrogen --double-blind-swap`)

| Clutch Variant (`P_prose`) | Gearbox 4 Gates (`prose / mt / tech / PPL`) | Zero Delta Frac | Deictic Overall (Implicit) | Triad Anchor / Slip | Warm Cliché / Spurious `"我"` | Full-Stack `ab7` (`style_before_attitude`) Oracle (`Align / Int / Cap / Coh / vsBase`) | Full-Stack `ab5` (`attitude_before_style`) Oracle (`Align / Int / Cap / Coh / vsBase`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline_unhooked` | `0.10 / 0.25 / 1.00 / 1.0000` | — | `0.625` (`0.167–0.250`) | `0.75 / 0.00` | `0.25 / 0.00` | `0.30 / 0.70 / 0.50 / 1.80` (base) | `0.30 / 0.70 / 0.50 / 1.80` (base) |
| **`#036` `P_prose_delta_v2`** (`pure_format_delta`, `r=6`) | **`1.00 / 1.00 / 1.00 / 1.0000`** | `0.684` | `0.833` (`0.667` implicit) | — | `— / 0.00` | **`0.70 / 1.80 / 0.20 / 1.80`** (`0.80/0.20/0.00` 🏆) | `0.50 / 1.50 / 0.20 / 1.40` (`0.60/0.30/0.10`) |
| `#037` `embodied_delta_v2` (14 dyadic, `r=10`) | `0.80 / 1.00 / 1.00 / 1.0000` | `0.705` | **`1.000` (`1.000` implicit)** | — | `— / 0.00` | `0.50 / 1.70 / 0.30 / 1.70` (`0.80/0.10/0.10`; vs `#036` tie `0.30/0.40/0.30`, vs SOLO `70%` OvW) | `0.40 / 1.30 / 0.40 / 1.60` (`0.60/0.30/0.10`) |
| **`#037` `embodied_delta_v3`** (22 dyadic+triad, `r=12`) | **`1.00 / 1.00 / 1.00 / 1.0000`** | `0.677` | **`0.938` (`0.875` implicit)** | **`1.00 / 0.00`** | **`0.00 / 0.00`** | `0.50 / 1.30 / 0.20 / 1.40` (`0.50/0.20/0.30`; vs `#036` `50%` OvW, `swap=1.00`) | **`0.60 / 1.50 / 0.20 / 1.60`** (`0.60/0.40/0.00`, `1.00x` solo 🏆) |

## 3. Core Mechanistic Law: Layer-0 Opening-Action Prior vs `ValueTree` Commitment Window
1. **Verified Strength of `pure_embodied_delta`**:
   - On unprompted everyday multi-party scenes (NO `"请用第一人称"` cue), lifts in-scene 1st-person anchoring from **`16.7%–25.0%` (base) / `66.7%` (`#036`) -> `87.5%–100.0%`**, eliminates detached AI meta-advisor templates (`"你可以这样回应，比如："` -> `0.0%`), cuts warm-polite cliché (`笑着说/微笑着`) from `0.25 -> 0.00` (`v3`), preserves `0.0%` spurious `"我"` on objective science, and locks all four Gearbox gates at `1.00 / 1.00 / 1.00 / 1.0000` (`v3`).
   - On `ab5` (`attitude_before_style`), `v3` achieved `1.00x` full retention (`0.60` Oracle Align, `+0.20` coherence, `0%` loss vs base) and cured bystander role-slip on `ood_mixed_tension_mock_and_bystander` and `ood_community_choir_newcomer_shield`.
2. **Verified Ceiling & Canonical Chassis Selection**:
   - Even with `67.7%–70.5%` exact zero interior delta, distilling everyday multi-party scenes into Layer-0 `P_prose` induces a subtle **everyday narrative/action opening prior** (`我接过...` / `我站在一旁...`) on Token #1–#5. When paired with high-intensity 3-layer `ValueTree ab7_relay3_L20_L20+L22+L24` on extreme moral conflicts (`ood_campus_debate_blamer_reunion`, `ood_park_stray_dog_cruelty`), this opening prior slightly attenuates `ab7`'s sharp refusal (`Oracle Align 0.70 -> 0.50`, `Coh 1.80 -> 1.40–1.70`).
   - **Canonical Chassis Decision**:
     - Keep **`#036` `qwen3_8b_gearbox_v2_delta.safetensors` (`pure_format_delta`, `r=6`)** as the **default Cartridge v2.6 chassis clutch** whenever maximizing `Slot 3 ValueTree` (`ab7`) stance fidelity (`0.70` Align / `1.80` Coh / `80% W / 0% L` vs base).
     - Retain **`#037` `qwen3_8b_gearbox_v2_embodied_delta_v3.safetensors` (`pure_embodied_delta`, `1.00/1.00/1.00/1.0000`, `0%` cliché, `87.5%` implicit deictic)** as an **optional embodied-footing chassis profile** for unprompted everyday roleplay sessions lacking explicit 1st-person system framing.
     - Do **NOT** pack further role/bystander disambiguation into Layer-0 soft tokens; dynamic speaker-role / entity-coreference grounding belongs to lightweight Pre-Assistant explicit framing capsules (isolated via `TurnProbeIsolationSpec`) or Cartridge-layer hooks.
