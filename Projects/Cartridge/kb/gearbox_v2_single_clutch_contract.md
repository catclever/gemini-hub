---
title: Gearbox v2 Single-Clutch Runtime Update
description: Updates Cartridge Gearbox v2 runtime contract from multi-gear 1-of-N
  to strict single pure-structure P_prose clutch (gearbox_v2_clutch).
date: '2026-12-01'
---

# Gearbox v2 Single-Clutch Runtime Update (`gearbox_v2_clutch`)

Supersedes the earlier multi-gear (`P_prose` / `P_laconic` / `P_socratic` / `P_scene`) portion of `two_engine_chassis_and_four_slot_charter.md`.

## Runtime Constraints
- **Format ID**: `GEARBOX_CLUTCH_FORMAT_ID = "gearbox_v2_clutch"` (legacy `"gearbox_v2_stage1a"` accepted on load; `"gearbox_v2_multigear"` rejected with `ValueError`).
- **Single Clutch**: `CANONICAL_GEARBOX_CLUTCH_NAME = "P_prose"` is the sole permitted clutch per language (`["zh", "en", "ja", "fr"]`); `resolve_gear(lang)` takes only `lang`.
- **Removed Controls**: `--gear` CLI flag, `/gearbox gear` REPL command, `set_gearbox_gear`, `gearbox_gear`, and `STANDARD_GEARBOX_GEARS` were removed from `play.py`, `pipeline/backends/__init__.py`, `pipeline/backends/base.py`, `mlx_backend.py`, and `torch_backend.py`.
- **Preserved Architecture**: Layer-0 Turn-Local Pre-Assistant splice, `t >= 64` 4-step fade schedule, and Slot 4 micro-capsule joint splice remain unchanged.
- **Canonical PoC Bundle**: `cartridges/Qwen3-8B_george_weasley_v2_3_poc/gearbox/qwen3_8b_gearbox_v2.safetensors`.
