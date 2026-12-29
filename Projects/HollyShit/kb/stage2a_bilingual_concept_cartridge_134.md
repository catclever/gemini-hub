---
title: 'Stage 2A Hot-Mountable Bilingual Constituent Concept Cartridge (#134, Epic
  #129)'
description: 'Stage 2A (#134) inference-time SONAR_200-free MountableBilingualConceptHead
  (16k AlphaBPECartridge + ENBPEConstituentComposer + ZHConstituentAdapter + Character-to-BPE
  Span Bridge) hot-mounted zero-shot onto autonomous P1-UG achieves 6/6 PASS on #132
  Zero-Shot Gate A (T1=91.7%, T2=81.2%/81.2%, T3=93.8%/87.5%, T4=100%/81.2%, T5=79.9%/99.2%/99.6%,
  h_sub=0.9957) and 100.0%/100.0% EN_ACTIVE/EN_PASSIVE exact full-sentence match on
  #133 Gate B (0.00 CU MPS).'
date: '2026-12-29'
domain: architecture/phase1-ug-stage2a
---

## Context & Objective

Stage 2A (`#134`, under Epic `#129` `universal_grammar_true_zgod_research_129`) resolves `#133`'s cross-lingual lexical bottleneck (`P1 v3` `zho_Hans`-only `PCA-64` had `paired_span_cos = 0.070`, leaving `#132` Zero-Shot Gate A at `3/6` and `#133` Gate B `EN_ACTIVE / EN_PASSIVE` full-sentence exact match at `10.4% / 12.5%` due to unaligned English verbs) while fulfilling on-demand vocabulary cartridge mountability (`0.00 CU` local Apple Silicon MPS, `100%` `SONAR_200`-free at inference time, strict `#076` zero overlap with `#132`).

## Core Architecture (`experiments/zgod_chomsky_129/bilingual_concept_cartridge.py`)

1. **Per-Language Bare-Span Centered `SonarConceptBasis` (`v2`)**:
   - Fits per-language bare-span centroids `mu_sonar_zh` (`||mu_zh|| = 0.718`) and `mu_sonar_en` (`||mu_en|| = 0.790`, raw `cos(mu_zh, mu_en) = 0.707`) on `#076`-audited wild constituents (`5,200` ZH + `7,193` EN spans; `0` `#132` overlap), plus top-`256` (`81.4%` var) and top-`64` (`52.2%` var) FP64 right singular vectors `W_sonar_256` on `F.normalize(z_u - mu_lang)`.
   - Eliminates the shared-midpoint antipodal `±0.5*(mu_zh - mu_en)` language-ID axis collapse (`#133` teacher `64-D` pair cos `0.106 -> 0.412`), while keeping `F.normalize(project_256(z, is_zh=False)[..., :64])` bit-identical (`max_err = 5.96e-8`) to `project_64(z, is_zh=False)`.

2. **`MountableBilingualConceptHead` (`AlphaBPECartridge` + `ENBPEConstituentComposer` + `ZHConstituentAdapter`)**:
   - **English Constituent Path**: Mounts `checkpoints/p15_cartridge_omni16k` (`16,383` BPE pieces) pre-projected into `piece_sonar_256 (16384, 256)`.
     * **Zero-Residual Atomic Anchor**: Single-word 1-piece alphabetic spans (`is_single_atomic_piece == True`) bypass residual drift via exact `0.0` delta masking (`max_err = 5.96e-8` across `1,071` atomic words).
     * **Multi-Piece / Multi-Word Composer (`ENBPEConstituentComposer`)**: 2-layer Pre-LN Transformer (`d=256, n_heads=4`) over BPE piece `256-D` vectors + subword boundary embeddings (`whole/prefix/middle/suffix`) + frozen `P1 v3` `[z_god, h0_mean]` summary (`composer_gate = 0.316`), lifting held-out 10% wild multi-piece EN -> `SONAR_200 64-D` from `0.442` (`R@1 37.3%`) to **`0.745` (`R@1 78.8%`)**.
   - **Chinese Constituent Path (`ZHConstituentAdapter`)**: Closed-form FP64 Ridge initialization (`lam = 50.0`, held-out step-0 `cos = 0.791, R@1 = 91.7%`) + zero-init residual MLP (`3072 -> 512 -> 64`) reaching held-out 10% wild ZH **`cos = 0.866` (`R@1 = 97.8%`)**, paired with **Embedded ASCII Identifier Lock** (`alpha = 0.495`) blending embedded ASCII BPE vectors (`网关Lyra <-> Gateway Lyra`, `服务Atlas <-> Service Atlas`).

3. **Chomskyan Autonomy of Syntax + Zero-Shot Cartridge Hot-Mounting + Character-to-BPE Span Bridge**:
   - **Decoupled Hot-Mount Lifecycle**: `P1UGRoleFrameEncoder` trains Pass-1 syntax autonomously (`0` BPE/`SONAR_200` dependency, `backbone_lr_scale = 0.08`, `ug_seed = 133`), and `attach_bilingual_concept_head(ug_encoder, concept_head)` hot-mounts the distilled concept cartridge onto Pass-2 at inference time with **`0` post-mount syntax gradient steps** and `max_abs_diff == 0.0` on Pass-1 outputs (`tok_role_logits`, `frame_polarity`, `32-D h_sub`).
   - **Character-to-BPE Constituent Span Bridge**: Pools detached Pass-2 `tok_role_logits` across contiguous ASCII `[A-Za-z0-9]+` words (preventing mid-word shearing like `"fox" -> "fo" + "xhunter"`), preserves ASCII space `32` across non-adjacent word index gaps (`"red fox"` instead of `"redfox"`), strips leading English articles/oblique markers (`the/a/an/to/by`), and trims ASCII/CJK boundary punctuation (`；`, `。`, etc.) before `_span_concept_cache` lookup (`max_err == 0.0` across clause positions).

## Empirical Results (`740.87s` on Apple Silicon MPS, `0.00 CU`)

- **Hard Gate A (`#132` Zero-Shot, `0` overlap): `6/6` PASS** (vs `#132` `0/6`, `#133` `3/6`):
  - `T1` Cross-Lingual 4-Quad Role: **`91.7%`** (`>= 75%` PASS; vs `#133` `62.5%`)
  - `T2` ZH `被` Passive / `ZH_Act -> EN_Pass`: **`81.2% / 81.2%`** (`>= 75%` PASS; vs `#133` `81.2% / 68.8%`)
  - `T3` ZH Double-Neg / XLing Polarity: **`93.8% / 87.5%`** (`>= 75%` PASS)
  - `T4` 2-Clause Flip / XLing Graph Binding: **`100.0% / 81.2%`** (`>= 75%` PASS; vs `#133` `100.0% / 68.8%`)
  - `T5` Token Role (`BEI / EN_PASS / ZH->EN`): **`79.9% / 99.2% / 99.6%`** (`>= 65%` PASS)
  - `32-D h_sub` Vocal-Cord Cosine: **`0.9957`** (`>= 0.9950` PASS)
- **Hard Gate B (`FrameNATRealizerProbe`, `N=48` Unseen Triples from Single `ZH_SVO` `z_ug`): `PASS`**:
  - `ZH_ACTIVE`: **`100.0%`** (`48/48`) | `ZH_PASSIVE_BEI`: **`97.9%`** (`47/48`) | `ZH_BA`: **`100.0%`** (`48/48`)
  - `EN_ACTIVE`: **`100.0%`** (`48/48`, Verb **`100.0%`**, vs `#133` `10.4%`)
  - `EN_PASSIVE`: **`100.0%`** (`48/48`, Verb **`100.0%`**, vs `#133` `12.5%`)
  - 2-Clause Flipped Graph (`C2；C1` -> Canonical `C1；C2`, `N=24`): ZH Binding **`87.5%`** (`4.2%` cross-bind err), EN Binding **`87.5%`** (`4.2%` cross-bind err).

## Residual Bottlenecks Audited for Stage 2B (Open-Domain Expansion)

1. **Unsegmented Multi-Word CJK Compound Boundaries in Pass-1**: While ASCII word-logit pooling eliminated English mid-word splits, whitespace-free 4–6 char technical CJK compound NPs (`"氢气氧化"`, `"碳氧化物还原"`, `"审计员林川"`) still occasionally mis-segment under Pass-1 trained only on `#133`'s 2–3 char synthetic nouns.
2. **Multi-Piece Inflected Verb & Modifier Margin**: Zero-shot `#132 T1` isolated entity cosine reached `0.409` (`56.2%` 48-way R@1), whereas unseen `-s/-es` inflected verbs (`cos = 0.223`, `33.3%` 24-way R@1) and multi-word modifier NPs (`"physics advisor"`, `"catalysis team"`) leave tighter raw margins than atomic nouns.
3. **Hard `;` / `；` Clause Split & Restricted SVO Arity**: Open-domain paragraphs require learned soft multi-event segmentation beyond semicolons (comma-spliced clauses, relative clauses) and variable argument arity (`0/1/2/3-arg`, copulas, discourse markers), while routing OOV proper names/numbers through Left-Brain `ExactSpanPointerSimplex` (`#123`).
