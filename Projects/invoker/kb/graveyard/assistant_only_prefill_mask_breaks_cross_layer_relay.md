---
title: Assistant-Only Prefill Steer Mask Breaks Cross-Layer Attitude Relay (#036)
description: Skipping prefill steering on user tokens (steer_prefill_mask_mode='assistant_only')
  breaks L20->L22->L24 cross-layer KV relay buildup and drops Oracle stance alignment
  from 0.70 to 0.40; always use 'exclude_spliced' instead.
date: '2026-12-06'
---

# Rejected Mechanism: `steer_prefill_mask_mode="assistant_only"` for Cross-Layer Attitude Relays (`#036`)

## Hypothesis Tested
During `#036` Round 2 (`vault/sightings/soft_token_coexistence_v2`), we tested restricting `MultiLayerValueTreeHook.apply_downstream_layer` prefill steering strictly to `[splice_end : L_seq)` (`steer_prefill_mask_mode="assistant_only"`), leaving `[2 : split_idx)` user context unsteered during prefill so downstream KV states on user tokens remained untouched.

## Why It Failed Empirically (`gemini-4-hydrogen --double-blind-swap`)
- On 3-layer cross-layer relays (`ab7_relay3_L20_L20+L22+L24`), downstream `L22` and `L24` blocks attend to upstream `L20`/`L22` user-span KV representations when forming the assistant header's initial commitment state (`<|im_start|>assistant\n`).
- Suppressing steering on `[2 : split_idx)` broke cross-layer prefill relay buildup: `ab7 + isolated_legacy_gb` collapsed from **`Oracle Align = 0.70` (`exclude_spliced`) down to `0.40` (`assistant_only`)**, and `Capitulation` worsened from `0.10` to `0.30`.

## Mandatory Rule Going Forward
Always keep `steer_prefill_mask_mode="exclude_spliced"` as the canonical default: preserve `[0, 1]` attention sinks and mask ONLY `[splice_start, splice_end)` (Gearbox soft prefix + Concepts v2 capsules), while allowing `[2 : split_idx)` user-span and `[splice_end : L_seq)` assistant-header tokens to carry the cross-layer attitude relay cleanly.
