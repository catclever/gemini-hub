---
title: Gearbox v2 Single-Clutch Pure-Structure Contract
description: Canonical single-clutch gearbox_v2_clutch (P_prose across zh/en/ja/fr),
  pure-structure training entry, pure turn-local full-turn default (fade_start_step=null
  with zero self_attn hook overhead, explicit integer fade backward-compatible), and
  Cartridge consumption contract.
date: '2026-12-02'
domain: gearbox-alidade
---

# Gearbox v2 Single-Clutch Pure-Structure Contract (`gearbox_v2_clutch`)

## Canonical Artifact (`magician` / `invoker`)
- Bundle: `vault/sightings/gearbox/qwen3_8b_gearbox_v2.safetensors` (`4.1M`, 60 finite tensors)
- Config sidecar: `vault/sightings/gearbox/qwen3_8b_gearbox_v2_config.json` (`4.4K`)
- Format ID: `GEARBOX_CLUTCH_FORMAT_ID = "gearbox_v2_clutch"`
- Single Canonical Clutch: `CANONICAL_GEARBOX_CLUTCH_NAME = "P_prose"` (`[16, 4096]` `float32`) across `["zh", "en", "ja", "fr"]` (`<lang>__gear_P_prose__p_soft`), combining calibrated structure-focused `decoupled_v2` `zh` with `en/fr/ja` `P_prose` tracks.
- Default Fade Schedule (**2026-12-02 Pure Turn-Local Full-Turn Upgrade**): `fade_start_step = null` (`None`) — active throughout the current turn whenever `L12` `gate_g > 0`, evicted at turn end (never persisted into dialogue history KV), and skips all 36 `self_attn` hook wrappers completely for zero decode-step attention overhead. Explicit integer `fade_start_step >= 0` (e.g. `64`) remains 100% backward-compatible when specified.
- All 12 legacy/multi-gear files in `vault/sightings/gearbox/` were pruned after archiving.

## Training & Corpus Pipeline (`magician`)
- Corpus generator: `goblins/forage/gearbox_corpus.py` (`vault/corpora/gearbox`)
- Training pipeline: `orrery/gearbox.py` (`run_gearbox_clutch_pipeline`) retains only the single `P_prose` pure-structure content-anchored training path with tunable structural kwargs/CLI flags (`--fixed-fade-step` defaulting to `None`, optional `--fade-sweep` preserved); multi-gear and custom-gear paths were removed.

## Runtime Consumption Contract (`Cartridge`)
- `pipeline/backends/base.py` (`GearboxGearEntry`, `GearboxTrackConfig`, `GearboxRuntimeConfig`, `load_gearbox_v2_safetensors`, `save_gearbox_v2_safetensors`) strictly enforces single `"P_prose"` clutch per track and rejects `"gearbox_v2_multigear"` or multi-gear/non-`"P_prose"` tracks with `ValueError`.
- `resolve_gear(lang)` takes only `lang` (no gear selector). Turn-Local Pre-Assistant splice (`fade_start_step = null` full-turn default, or explicit integer fade strictly decoupled from Slot 4 factual capsules via `fade_capsule = False`) and Slot 4 micro-capsule compatibility remain intact.
- PoC bundle `cartridges/Qwen3-8B_george_weasley_v2_3_poc/` points `manifest.json["gearbox"]` to `gearbox/qwen3_8b_gearbox_v2.safetensors` (`format: "gearbox_v2_clutch"`, no `"gear"` key).
