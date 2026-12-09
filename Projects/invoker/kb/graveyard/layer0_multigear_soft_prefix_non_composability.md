---
title: Layer-0 Multi-Gear Soft Prefix Non-Composability & Retirement
description: Why 1-of-N Layer-0 multi-gear soft prefixes failed orthogonal composability
  under softmax attention and were retired & archived into desktop zip.
date: '2026-12-01'
---

# Layer-0 Multi-Gear Soft Prefix Non-Composability & Retirement

## Context
Gearbox v2 initially explored a 1-of-N Layer-0 Turn-Local soft prefix suite (`P_prose`, `P_laconic`, `P_socratic`, `P_scene`, plus custom-gear hot-add) in `magician` (`invoker`) and `Cartridge`.

## Root Cause (Why Multi-Gear Was Retired)
1. **Non-linear Attention Interference**: Layer-0 soft prefixes enter `softmax(QK^T)V` alongside downstream semantic components (e.g., Slot 4 concept capsules, Slot 5 Synaptic Bridges), so arbitrary style/cadence gears cannot cleanly compose orthogonally without entangling content and style.
2. **Form-Content Entanglement**: Multi-gear behavioral prompts/prefixes baked topic and reasoning habits into the prefix, whereas downstream role/style customization belongs in prompt/concept layers while Layer-0 Gearbox should remain a single pure-structure fluency clutch.

## Resolution & Archive
- Archived all pre-cleanup multi-gear code and all 12 legacy/multi-gear sighting artifacts to:
  `/Users/kael/Desktop/magician_gearbox_multigear_archive_2026-12-01.zip` (18M, verified with `unzip -tq`, pre-cleanup commit `163833cac6aec6e04c8973869e4bc42b98d4e6d5` + `ARCHIVE_README.md`).
- Removed multi-gear selection flags (`--gear`, `/gearbox gear`, `set_gearbox_gear`, `STANDARD_GEARBOX_GEARS`, `gearbox_v2_multigear`) from both `magician` and `Cartridge`.
- Standardized strictly on a single canonical pure-structure `P_prose` clutch (`gearbox_v2_clutch`).
