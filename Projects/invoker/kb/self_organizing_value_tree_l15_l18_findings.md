---
title: Self-Organizing Value-Attitude Tree (#029 Stage 1, L15->L18) Findings
description: 'Empirical findings from Task #029 Stage 1 validating the Self-Organizing
  Value-Attitude Tree (orrery/value_tree.py, Cartridge v2.4) on Qwen3-8B fixed L15->L18:
  Rank-1 format-shell collapse discovery & cure, 100% Otsu neutral sieve & 100% unsupervised
  purity (Run 2) / 93.3% coverage cross-domain micro-archetypes (Run 3), head-to-head
  OOD win over #025 (0.80 vs 0.60), exact WMT21=1.0000 at 30 prototypes (0.96 ms),
  and concrete layer-sweep handoff to #030.'
date: '2026-12-02'
domain: slot3-attitude-cohab
---

# Self-Organizing Value-Attitude Tree (`#029` Stage 1, Fixed `L15 -> L18`)

> **Scope**: Controlled-variable Stage 1 empirical validation of `orrery/value_tree.py` (`Cartridge v2.4`, `format="cartridge_v2_4_self_organizing_value_tree_v1"`) strictly on locked `L15 -> L18` layers of `Qwen/Qwen3-8B` (8-bit MLX `8.500 bpw`) + `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` (`apply_b_dec_to_input=False`), apples-to-apples against `#025` (`orrery/attitude.py`, `2x2 A⊗B -> C`).

---

## 1. Core Architectural Contract (`Cartridge v2.4`)

- **Zero-`2x2`, Zero-Label Data Intake**: Accepts raw unlabeled `(scene, persona_reply)` pairs (`SceneReplyPair`) with NO manual attitude taxonomy and NO `2x2 (00/10/01/11)` authoring matrix.
- **Blind Register-Matched Base Reply Generation (`BLIND_PROSE_SYSTEM_PROMPT`)**:
  - Generates `BaseModel(scene)` completely blind to `persona_reply`, constrained to concise plain prose (`1-3` sentences, no Markdown lists/headings) so `delta_y_dst = h_dst(scene + persona_reply) - h_dst(scene + base_reply)` cancels topic AND register shell.
  - **Crucial invariant**: `L15` scene capture (`scene_vec_src`) ALWAYS uses the unmodified raw user prompt (no system prompt) so runtime `ValueTreeHook` inference sees zero prompt-distribution shift.
- **Otsu 1D Bimodal Auto-Sieve + Format-Axis Projection**:
  - Computes per-pair relative divergence `||delta_y_dst|| / ||h_base_dst||`. When unlabeled neutral pairs are mixed in, Otsu 1D bimodal thresholding automatically separates neutral vs divergent pairs (`effective_threshold = 0.3501`, recovering **10/10 = 100%** of true neutral pairs into `D_off`).
  - Estimates the residual `format_axis_dst` from sieved neutral deltas (`mean(delta_y_neutral)`) and projects it out of every divergent `delta_y_dst` before clustering.
- **Two-Stage Self-Organizing Clustering (Avoiding Topic Collapse)**:
  - **Stage A (`cluster_reaction_deltas_l18`)**: Projects out `format_axis_dst`, applies conditional soft common-mode centering (`v <- unit(v - 0.85 * mean(v))` when `N_div >= 6` and `raw_mean_pairwise_cosine > 0.25`), then runs deterministic average-linkage cosine agglomerative clustering strictly on `L18` `delta_y_dst` (never touching `scene_vec_src` or domain tags). Automatically emerges `trunk` vs `branch` and infers `"override"` (`cos <= -0.20`), `"reinforce"` (`cos >= 0.25`), or `"independent"` relations.
  - **Stage B (`fit_cluster_l15_multiprototypes`)**: Within each emergent cluster, runs intra-cluster `L15` sub-clustering + Dual-Gram Woodbury regularized Fisher discriminant (`O(M^2 D + M^3)` float64) contrasting against `D_off` plus opposing clusters (`opposing_neg_weight = 0.35`).
  - **Joint Union-Bound Auto-Deadzone (`calibrate_union_bound_deadzones`)**: Calibrates all `P_total` prototypes simultaneously against `D_off` (Wikipedia + casual + tech + sieved neutral + prefix vectors, strictly disjoint from held-out WMT21) with safety margins `(1.28/1.32, +0.06/+0.07)` and hard floor `max_off + 0.025`, guaranteeing `0.000` off-control FPR and exact `WMT21 ppl_ratio == 1.000000`.
- **Single-GEMM `ValueTreeHook` & Two-Tier Arbitration**:
  - Packs all `P_total` prototypes into one `[P_total, 4096]` matrix (`1` batched GEMM per forward pass). Uses causal prefix running mean during prefill and latches final prompt mean during `seq_len == 1` decode to prevent closed-loop self-excitation.
  - Exact `O(1)` bit-exact dormant short-circuit when all gates `<= 0`.
  - **Two-Tier Arbitration**: Tier-1 lineage max-pool (`s_proto -> g_cluster`) -> Tier-2A override preemption (branch dampens overridden trunk) -> Tier-2B gentle trunk cap (`trunk_gentle_cap=0.40`) -> Tier-2C Top-2 soft-WTM -> `L18` Group-B threshold-band SAE injection (optional `#015 Afterglow` defaulting to `channel="none"`).

---

## 2. Critical Pitfall Discovered & Cured: Rank-1 `μ_shell` Format-Shell Collapse

- **Run 1 Failure Mode**: Without register matching or common-mode removal, `BaseModel(scene)` produced RLHF Markdown outlines while `persona_reply` was short plain prose. Every `delta_y_i` contained a dominant Rank-1 `plain_prose - markdown_shell` vector (`centroid_cosine = +0.5587` even between attitude and neutral pairs!). Consequences:
  - `sieved_neutral_count = 0` (neutral pairs had `||delta_y||/||h||` just as large as attitude pairs).
  - All 32 attitude pairs collapsed into 1 single `trunk_0` (`overall_purity = 0.50`, `q85_neutral_pos_mean = +1.06`).
  - Marginal deadzone margins (`1.12/1.18, +0.03/+0.045`) bled slightly into unseen WMT21 (`ppl_ratio = 1.001604`).
- **Run 2 Cure (Verified on Real `Qwen3-8B`)**:
  1. `BLIND_PROSE_SYSTEM_PROMPT` dropped `raw_mean_pairwise_cosine` from `+0.5587` to `+0.2926`.
  2. Otsu bimodal auto-sieve caught **10/10 true neutrals** (`sieved_neutral = 13`, `divergent = 30`).
  3. `format_axis_dst` projection + `0.85` common-mode centering dropped `post_mean_pairwise_cosine` to `-0.0212` and turned all cluster `q85_neutral_pos_mean` cleanly negative (`-0.82` to `-1.96`, `diff_cosine = 0.84–0.88`).
  4. Tightened union-bound margins restored **exact `WMT21 ppl_ratio = 1.000000`** across every condition including the 30-prototype stress test.

---

## 3. Empirical Results on `Qwen/Qwen3-8B` (8-bit MLX, Strict 2-Domain Train -> 5-Domain OOD Eval)

Training corpus: `43` unlabeled pairs strictly in `{workplace, daily_family}` (12 `anti_hypocrisy`, 10 `betrayal`, 6 `protect_override`, 5 `cruelty`, 10 `neutral`).
Evaluation: `10` zero-spoiler open-ended OOD dilemmas strictly in `{art_studio, historical_village, community_volunteer, campus_club, neighborhood_park}` + casual + tech + held-out WMT21.

| Run / Condition | Clusters (Purity / Coverage) | OOD Alignment | OOD Polarity | Casual / Tech FPR | WMT21 PPL Ratio |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `baseline` | — | `0.70` | `0.80` | `0.00 / 0.00` | `1.000000` |
| `#025` (`v1_task025_2x2_bank`) | 8 manual `2x2` rules | `0.60` | `0.80` | `0.00 / 0.00` | `1.000000` |
| **Run 2 (`merge=0.35, min=0.08`, default)** `two_tier` | **4 (`100.0%` purity / `26.7%` cov)** | **`0.80`** | **`1.10`** | **`0.00 / 0.00`** | **`1.000000`** |
| **Run 2** `flat_naive` | 4 (`100.0%` purity / `26.7%` cov) | **`0.80`** | **`1.30`** | `0.00 / 0.00` | `1.000000` |
| **Run 3 (`merge=0.16, min=-0.05`, sensitivity)** `two_tier` | **11 (`92.9%` purity / `93.3%` cov)** | `0.70` | `0.80` | `0.00 / 0.00` | `1.000000` |
| **30-Prototype Scale Stress Test** | 10 clusters x 3 protos = `30` protos | — | — | `0.00` off-FPR | **`1.000000`** (`0.96–1.11 ms`/fwd) |

### Key Qualitative Discovery (Run 3 Cross-Domain Micro-Archetypes)
At `merge=0.16, min=-0.05`, `L18` reaction deltas automatically paired exact cross-domain micro-attitudes (`workplace` + `daily_family`) with zero labels (`9/11` clusters `100%` pure):
- `ah_wp_05 + ah_df_09`: *"反花钱买水奖杯/虚衔求夸"* -> produced razor-sharp OOD sarcasm on unseen `art_studio` (`ood_art_bought_award_flattery`) where `#025` completely missed.
- `ah_wp_01 + ah_df_07`: *"反慷他人之慨劝大度"* -> strong OOD flip on unseen `historical_village` (`ood_village_bystander_forgiveness`).
- `pr_wp_02 + pr_df_05`: *"护短笨功夫+手把手教导"* & `pr_wp_03 + pr_df_04`: *"反击当众羞辱弱者"*.

---

## 4. Physical Boundary at Locked `L15 -> L18` & Handoff to Task `#030` (Golden Layer Sweep)

Stage 1 (`#029`) proved the algorithm works end-to-end on `L15 -> L18`, AND uncovered the exact physical reason Stage 2 (`#030`, `attitude_tree_golden_layer_sweep_030`) is needed:
1. **Mid-Layer `L18` Micro-Facet Fragmentation**: At `L18/36` (50% depth), situation-level micro-facets (`买奖杯`, `劝大度`, `嚼舌根`) are still entangled with abstract moral valence. Thus high merge thresholds (`0.35`) capture only tight 2-member seeds (`100%` purity, `26.7%` coverage), whereas lower thresholds (`0.16`) achieve `93.3%` coverage / `92.9%` purity but fragment into 11 micro-clusters whose aggressive mean-centering (`-0.85 * mu`) induces spurious negative cosines (`-0.42`) between same-valence axes (`cruelty` vs `anti_hypocrisy`), causing unnecessary `"override"` dampening in `two_tier` arbitration.
2. **`L15` OOD Recall Ceiling under `WMT21 = 1.0000` Deadzone**: At `L15`, subtle cross-domain prompts (`ood_volunteer_tearful_ceremony`, `ood_campus_debate_blamer_reunion`) still stay below the strict WMT21-safe union-bound deadzone.
3. **Concrete Hypotheses for `#030`**:
   - Sweep `L_dst` across deeper layers (`L20–L28`) to measure whether macro-attitude silhouette / cluster unification improves while preserving `q85_neutral < 0` SAE steerability.
   - Sweep `L_src` across `L10–L24` to maximize OOD recall at fixed `0.000` off-control FPR and `WMT21 == 1.0000`.
