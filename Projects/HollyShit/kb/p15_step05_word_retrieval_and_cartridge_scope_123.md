---
title: Step 0.5 决定性探针结论：证伪零样本超网络挂新词，确立「可插拔训练卡带 + Prompt 词级指针」架构 (#123)
description: 'Step 0.5 0-CU MPS probe (#123, 191.7s, full omni 1.07M rows) decisive
  verdict: (1) FALSIFIED zero-shot unseen-domain cartridge mounting via hypernetwork
  — every learned readout (D1/D5/D6 MLP & Ridge) drops 10x on 2,023 strictly unseen
  words (R@1 29.96%->3.14%) and LOSES to zero-param raw cosine Arm 0b (R@1 5.13%,
  R@20 19.27%), while D5 ties non-P1 D6 on seen words (29.96% vs 29.88%). (2) STRONG
  GO for trained modular word cartridges + word-level prompt pointer copy — seen R@5=51.8%,
  R@20=67.7%, 1-char typo win=95.37% (95.09% at coarse k=128!), and D5 hits lowest
  16k collision (0.74% >0.95). (3) Never intersect omni word freq with 1934 web2 lexicon
  (drops plurals/-ed/-ing by ~13pp); mine en_core_16k by pure omni Train freq + repeated-char
  junk filter.'
date: '2026-12-25'
---

# Step 0.5 Decisive 0-CU MPS Probe: Sentence `z_god` -> Word Retrieval & Clean Full-Omni Sweep (`#123`)

## 1. Execution & Provenance
- **Task**: `#123` (`probe_p15_step05_sentence_to_word_retrieval_123`), local Apple Silicon MPS (`0 CU`, `127s` omni stream + `191.7s` MPS probe).
- **Data**: Full `omni_knowledge_corpus.jsonl` (`1,072,247` rows streamed, `311,791` EN train turns, `1,500` strictly held-out `val_omni_en` turns = `7,063` beats + `189` `val_50k_en` turns = `271` beats).
- **Artifacts**: `scratch/build_omni_freq.py`, `scratch/probe_p15_step05_retrieval.py`, `scratch/probe_p15_out/probe_p15_step05_results.json`.

## 2. Clean Part A — Identical Top-16,384 Omni Frequency-Ranked Words (`D1..D6`)

| Descriptor | Dim | PR | PC1% | `nn_p50` | `nn_p95` | `>0.95%` | `>0.98%` | Worst Real Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `D1_z_god` | 1024 | 27.81 | 7.92% | `0.9388` | `0.9791` | `35.42%` | `4.54%` | `ess/sess=0.999, aa/a=0.999` |
| `D2_z_god_spool` | 2048 | 30.27 | 6.92% | `0.9299` | `0.9752` | `26.46%` | `2.96%` | `aa/a=0.999, ess/sess=0.999` |
| `D3b_4zone_hsub` | 2184 | 39.54 | 7.01% | `0.8691` | `0.9385` | `2.28%` | `0.02%` | `aa/a=0.993, compliant/complaint=0.980` |
| **`D5_exact_edge_hsub`** | **2440** | **68.91** | **4.69%** | **`0.8131`** | **`0.9119`** | **`0.74%`** | **`0.04%`** | `complementary/complimentary=0.986` |
| `D6_non_p1_spelling` | 320 | 74.04 | 4.33% | `0.7668` | `0.8893` | `1.58%` | `0.21%` | `transactional/transnational=0.987` |

## 3. DECISIVE Part C — Beat `z_god` -> Word Retrieval (`8,192` Pool: `6,169` Seen + `2,023` Strictly Unseen)
Evaluated on `2,025` held-out Val beats (`6,288` seen occurrences, `955` unseen occurrences; `13,614` seen + `1,610` unseen 1-char edit/transposition hard distractor pairs):

| Arm | Seen `R@1` [95% CI] | Seen `R@5` | Seen `R@20` | Seen `1c Win%` | **UNSEEN `R@1` [95% CI]** | **UNSEEN `R@5`** | **UNSEEN `R@20` [95% CI]** | **UNSEEN `MRR`** | **UNSEEN `1c Win%`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Chance Floor | `0.01%` | `0.06%` | `0.24%` | `50.0%` | `0.01%` | `0.06%` | `0.24%` | `0.001` | `50.0%` |
| **Arm 0b (Zero-Param `cos`)** | `3.32%` `[2.9,3.7]` | `6.84%` | `12.60%` | `80.58%` | **`5.13%` `[3.8,6.6]`** | **`10.99%`** | **`19.27%` `[16.9,22.0]`** | **`0.0829`** | `80.12%` `[78.2,82.0]` |
| Arm 1 (`D1: z_god` MLP) | `26.61%` `[25.5,27.7]` | `48.30%` | `65.98%` | `95.36%` | `3.66%` `[2.5,4.8]` | `8.59%` | `16.96%` `[14.6,19.4]` | `0.0690` | `77.52%` |
| **Arm 2 (`D5` MLP, k1024)** | **`29.96%` `[28.8,31.0]`** | **`51.77%`** | **`67.73%`** | **`95.37%`** | `3.14%` `[2.1,4.3]` | `7.12%` | `17.59%` `[15.3,20.1]` | `0.0608` | `80.37%` `[78.5,82.2]` |
| Arm 2 (`D5` MLP, **k128**) | `26.26%` `[25.2,27.4]` | `48.43%` | `65.04%` | `95.09%` | `2.72%` `[1.8,3.8]` | `6.49%` | `17.28%` `[15.0,19.7]` | `0.0579` | `79.44%` |
| Arm 3 (`D6` Non-P1 MLP) | `29.88%` `[28.8,31.0]` | `50.13%` | `67.73%` | `95.53%` | `2.51%` `[1.6,3.6]` | `7.96%` | `16.54%` `[14.5,19.0]` | `0.0588` | `76.27%` |
| Arm 4a/4b (Ridge `D5/D6`) | `7.47 / 6.03%` | `10.5 / 11.8%` | `14.7 / 20.1%` | `75.9 / 80.0%` | `0.42 / 0.42%` | `1.26 / 1.88%` | `3.56 / 4.50%` | `0.011 / 0.015` | `65.6 / 74.0%` |

## 4. Decision Gate Verdict & Architectural Scope
1. **Zero-Shot Unseen-Domain Cartridge Mounting via Hypernetwork: FALSIFIED (NO-GO)**.
   - Every learned readout (`D1`, `D5`, `D6`, MLP and Linear Ridge) drops **~10x** on strictly unseen words (`29.96% -> 3.14% R@1`) and **loses to zero-param raw cosine `Arm 0b` (`5.13% R@1 / 19.27% R@20`)**. Moreover, `D5` and non-P1 `D6` tie on seen words (`29.96%` vs `29.88%`), proving high seen accuracy comes from trained word mappings rather than P1 zero-shot transfer.
2. **Trained Modular Word Cartridges + Word-Level Prompt Pointer Copy: STRONG GO**.
   - On seen words, even a 2-layer readout from single-beat `z_god` reaches **`R@5=51.8%, R@20=67.7%`** and **`95.37%` 1-char-typo pairwise win rate** (holding **`95.09%`** under coarse `k=128`!).
   - **Correct On-Demand Cartridge Architecture**:
     - Base bedrock `0..7999` (`#098` chars) always mounted;
     - Modular pluggable **trained** cartridges (`en_core_16k.safetensors`, initialized from `D5`, storing trainable rows + log-unigram prior + factorized `[lead_space, case]` head — mount/unmount per language/domain; new domains added via lightweight frozen-trunk cartridge-row fine-tuning, NOT zero-shot hypernetwork magic);
     - True zero-shot OOV / rare entities / numbers handled by **word-level `ExactSpanPointerSimplex`** copying from turn-start prompt spans (`oov_in_prompt = 28.5%`).
3. **Cartridge Vocabulary Construction Rule (Critical Bug Caught in Part B)**:
   - Intersecting `omni` word counts with 1934 `web2` (`en_lexicon_v45`) silently drops common English plurals & `-ed/-ing` inflections (`goals`, `tips`, `countries`, `created`, `following`), depressing `M=16k` coverage to `84.16%` (`80.29%` on `50k` vs `91.96%` at `M=8k` in Step 0 without `web2` intersection). Build `en_core_16k` directly from `omni` Train frequency (`[a-z]+`, `min_freq >= 5`, regex-rejecting repeated-char noise like `^(.)\1{2,}$`) WITHOUT intersecting `web2`.
