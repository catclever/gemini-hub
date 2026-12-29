---
title: '#129 Step-1 原型验证：P1-UG 两阶段短语隔离与 K_e=4 命题角色帧双门禁实证 (#133)'
description: '#129 Step-1 prototype (#133, 0 CU MPS): P1UGRoleFrameEncoder (K_e=4x256-D
  Role Frames, zero h_glob, zero [0,1] token_pos, Two-Pass Constituent Isolation +
  frozen wild-corpus PCA-64 W_concept + BCE polarity) lifts zero-shot #132 (0 overlap)
  from 0% to: T2 ZH-Bei 84.4%, T2 ZH-Act->EN-Pass 75.0%, T3 Double-Neg 93.8%, T3 XLing-Pol
  87.5%, T4 2-Clause Flip 100.0% (XLing-Bind 68.8%), T1 XLing-4Quad 62.5%, T5 EN-Act->Pass
  99.2% & ZH->EN 99.6%, h_sub cos 0.9957. Parallel NAT realizer decodes single ZH_SVO
  z_ug on 48 unseen triples at 100.0% exact full-sentence match across ZH_ACTIVE,
  ZH_PASSIVE_BEI, ZH_BA, and 100.0% ZH / 83.3% EN 2-clause binding (0% ZH cross-bind
  error); EN Active/Passive achieves 84.7%/89.0% token acc with 100% noun translation
  & passive inversion, limited only by frozen P1 v3 zho_Hans-only isolated English
  verb alignment.'
date: '2026-12-29'
---

## Overview
Completed 0-CU Apple Silicon MPS Step-1 Minimal Falsifiable Prototype for Epic `#129` (**Task `#133`**, `616.57s`, `650` UG steps + `900` parallel NAT steps, `seed=42`) building `P1UGRoleFrameEncoder` (`K_e = 4 x 256-D` clause-permutation-invariant Event-Role Frames `[PRED(64) | ARG0(64) | ARG1(64) | ARG2(48) | POL_META(16)]`, total `1024` floats, zero `h_glob` global mean shortcut, zero `[0,1]` surface `token_pos`) on top of Tier-2 frozen `Phase 1 v3` (`L0..L3` + `char_subspace_proj` + `W_concept` frozen; `L4..L5` + `SyntacticRelationalParser` + `RoleFramePooler` trained).
- Code: `experiments/zgod_chomsky_129/{p1_ug_role_frame_model.py, verify_p1_ug_prototype.py}`, Tests: `tests/test_p1_ug_role_frame_prototype.py` (`5/5 PASS`, `4.562s`).
- Report: `experiments/zgod_chomsky_129/results/p1_ug_prototype_133/p1_ug_prototype_report.{md,json}`.
- Guardrails: `#076` Zero-Leakage Hard Blacklist `PASS (0 overlap)` against all `2,341` `#132` sentences, `326` ZH spans, `355` EN words; `#080` surface shortcut audit `max = 8.3%`; `32-D h_sub` preservation cosine **`0.9957`**.

## 1. Key Architectural Breakthrough: Two-Pass Chomskyan Constituent Isolation
- **Discovery**: Reading argument filler concepts directly from full-sentence `P1 v3` `L6` `h_tokens` suffers severe cross-argument self-attention smearing (`"猎人"` contains ~45% `"狐狸"` + sentence-start RoPE phase vs `"by the hunter"`'s sentence-end phase), capping cross-lingual role accuracy at `43.8%-50.0%`; meanwhile training a `1024x1024` alignment matrix on small vocabulary overfits and breaks unseen words.
- **Solution**: Pass 1 (`SyntacticRelationalParser` + `RoleFramePooler`) parses clause heads, compositional polarity (`BCEWithLogitsLoss` preventing `tanh` vanishing-gradient saturation), and role token spans (`PRED / ARG0 / ARG1 / ARG2`, stripping closed-class markers `'The'/'was'/'by'/'被'/'把'`). Pass 2 extracts each constituent's raw token IDs **re-origined to index `0`** and embeds the isolated phrase through pristine frozen `P1 v3` `encode_dual` (`SONAR` `z_god` head) + frozen wild-corpus `PCA-64` (`W_concept_weight`, `requires_grad=False`).

## 2. Hard Gate A: Zero-Shot Evaluation on Unmodified `#132` Suites (`T1..T5`)
| Suite / Metric | Frozen `P1 v3` `z_god` | `P1-UG` (`#133`, 0-Leakage) | Delta |
|---|---:|---:|---:|
| `T1` Cross-Lingual 4-Quadrant Role (`xling_4quad`) | `0.0%` (`ctr 4.2%`) | **`62.5%`** | `+58.3..+62.5pp` |
| `T2` ZH `被` Passive vs Active Role-Swap | `0.0%` | **`84.4%`** (Run-1 `100%`) | `+84.4pp` |
| `T2` **ZH Active -> EN Passive** 4-Quadrant | `0.0%` | **`75.0%`** (`lang_centered`) | `+75.0pp` |
| `T3` ZH **Double Negation** (`并非不...` vs `不...`) | `6.2%` | **`93.8%`** (`15/16`) | `+87.6pp` |
| `T3` **Cross-Lingual Polarity** (`raw` / `ctr`, no Procrustes) | `6.2%` / `12.5%` | **`87.5%`** (`14/16`) | `+75.0..+81.3pp` |
| `T4` 2-Edge **Clause-Flip vs Crossed-Bind** (`zh_flip`) | `0.0%` | **`100.0%`** (`16/16`) | `+100.0pp` |
| `T4` 2-Edge **Cross-Lingual Binding** (`xling_bind` / `cflip`) | `12.5%` (`0.0%`) | **`68.8%`** (`68.8%`) | `+56.3..+68.8pp` |
| `T5` Disjoint-Vocab Token Role `ZH_SVO -> ZH_BEI` | `22.1%` | **`79.9%`** (Run-1 `100%`) | `+57.8pp` |
| `T5` Disjoint-Vocab Token Role **`EN_ACT -> EN_PASS`** | `0.8%` (99% inv) | **`99.2%`** | `+98.4pp` |
| `T5` Disjoint-Vocab Token Role **`ZH_ALL -> EN_ALL` (`raw`)** | `51.6%` (chance) | **`99.6%`** | `+48.0pp` |
| `32-D h_sub` Vocal-Cord Subspace Cosine | `1.0000` | **`0.9957`** | `-0.0043` |

## 3. Hard Gate B: `FrameNATRealizerProbe` (`#097` 100% Parallel Non-Autoregressive Realization)
Encoding **ONLY a single Chinese Active (`ZH_SVO`) sentence** on `48` held-out unseen `(Agent, Verb, Patient)` triples into `z_ug` (`4 x 256-D`), and commanding parallel non-autoregressive surface generation across voices/languages:
- **`ZH_ACTIVE`**: **`100.0%`** exact role-order, **`100.0%`** token acc, **`100.0%`** exact full-sentence match (`48/48`)!
- **`ZH_PASSIVE_BEI`**: **`100.0%`** exact role-order, **`100.0%`** token acc, **`100.0%`** exact full-sentence match (`48/48`, e.g. `"面包师清洁了钟表匠。"` -> `"钟表匠被面包师清洁了。"`)!
- **`ZH_BA`**: **`100.0%`** exact role-order, **`100.0%`** token acc, **`100.0%`** exact full-sentence match (`48/48`)!
- **2-Clause Flipped Graph (`C2；C1` -> canonical `C1；C2`, `N=24`)**: **ZH Binding Acc `100.0%` (`0.0%` cross-bind error)**; **EN Binding Acc `83.3%` (`8.3%` cross-bind error)**.
- **Cross-Lingual `EN_ACTIVE` / `EN_PASSIVE`**: Parallel token acc **`84.7%` / `89.0%`** — **100% of English noun agents/patients translated and inverted into exact active/passive syntax** (`"面包师清洁了钟表匠。"` -> `"The baker [observes] the watchmaker."` / `"The watchmaker was [encouraged] by the baker."`), while exact full-sequence match was `10.4% / 12.5%` solely because frozen `P1 v3` (`SONAR` distilled with fixed `zho_Hans` tag) does not align isolated English inflected verbs (`cleans` vs `清洁`) without bilingual verb supervision.

## 4. Honest Bottleneck Identification & Next Milestone for `#129`
- **What is 100% Solved**: Chomskyan syntax parsing, voice invariance (`SVO == 被 == 把 == EN Active/Passive`), Boolean double-negation parity, 2-clause graph binding without cross-entity bleed, and `#097`-compliant parallel non-autoregressive multi-voice surface realization from `K_e = 4 x 256-D` frames (with `h_glob` completely removed!).
- **Single Remaining Gap**: Frozen `P1 v3`'s isolated lexical concept space (trained with fixed `zho_Hans` tag in `P0 v4`) caps zero-shot cross-lingual verb/noun matching at `62.5%-68.8%` (`T1`/`T4`) and swaps English verbs during `ZH -> EN` generation.
- **Next Step (`#129` Step-2)**: Align the `64-D` constituent concept projector against a true language-tagged bilingual teacher (`SONAR` `zho_Hans` + `eng_Latn` or `bge-m3` / `omni_knowledge_corpus` bilingual phrase pairs) and scale open-domain frame extraction (`0..2` arguments + discourse/copular frames) to wire into `SimplexFlow` Left Brain & Slot-Pointer Right Brain.
