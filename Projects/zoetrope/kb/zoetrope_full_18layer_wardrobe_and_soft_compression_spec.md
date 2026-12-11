---
title: Zoetrope 18-Layer Wardrobe & Soft Compression Spec (#016)
description: 18-layer wardrobe hierarchy, 24 modular 3D parts (0/0 body clips), dual-BVH
  concavity guard, soft fox-ear compression under hats, and incremental single-layer
  reel baking (#016).
date: '2026-12-11'
---

# Zoetrope Full 18-Layer Wardrobe, Concentric Radial Shells & Soft Compression Spec (#016)

## 1. 18 Canonical Wardrobe Layers & Concentric Radial Shell Hierarchy
Defined in `parts/part_spec.py` (`WARDROBE_LAYERS`, 100% backward-compatible with original 7 `SLOT_CONTRACTS` & `SLOT_UV_ATLAS_BOXES`):
- **Concentric Skin-to-Outerwear Clearance Order**:
  - `body_base` (`0.0mm`, pure skin — zero painted-on underwear)
  - `legwear` (`+2.2mm`, e.g., `legwear_overknee_socks`)
  - `underwear_top` / `underwear_bottom` (`+2.5mm`, e.g., `underwear_bralette`, `underwear_brief`)
  - `inner_top` (`+6.0mm`, e.g., `inner_top_camisole`)
  - `footwear` (`+6.8mm`, e.g., `footwear_mary_janes`, convex-sliced foot hull with ankle collar `z <= 0.042` locked to `Foot`/`ToeBase` bones)
  - `bottom` (`+8.5mm`, e.g., `bottom_skirt_a_line`, naturally partially overlaps `legwear_overknee_socks` via per-pixel Reverse-Z depth)
  - `top` (`+13.5mm`, e.g., `top_puff_sleeve`, `top_fitted`)
  - `gloves_wrist` (`+4.6mm`, e.g., `gloves_fingerless`)
  - `outerwear` (`+20.0mm`, e.g., `outerwear_cloak`)
  - `neckwear` (`neckwear_ribbon_choker`)
- **Fully Decoupled Head & Accessory Layers**:
  - `hair`, `tail`, `ear_acc` (`headwear_fox_ears`), `hair_ornament` (`hair_ornament_ribbon`), `headwear` (`headwear_witch_hat`), `face_acc` (`face_acc_glasses`), `prop` (`prop_teacup`).
- **24 Canonical Parts**: All 14 original parts preserved + 10 new anatomical parts (`parts/build_parts.py`), verified at **0/0 rest & pose body clips** across `xiaoan_full` and `kaelina_curvy` (`assets/parts/wardrobe_18layer_report.json`).

## 2. Exact Dual-BVH Zero-Clipping Guard (`_enforce_zero_body_vertex_penetration`)
- Narrow concavities (cleavage valley, crotch crease, inter-toe crevices) cause single-pass normal pushes to cross into opposing body walls.
- Solution: `radial_concavity_guard=True` in `_build_live_body_shell` + 10-pass dual-BVH guard testing all 13,380 mannequin vertices against `BVHTree.FromBMesh(bm)` with `bm.normal_update()` each pass, plus convex-sliced squircle hull for `footwear_mary_janes`.

## 3. Soft Deformable Compression & `layer_rules` (`garments/state_engine.py`)
- Both `top_puff_sleeve` (under `outerwear_cloak`) and `headwear_fox_ears` (under `headwear_witch_hat`) implement UV-invariant `state_compressed` Shape Keys (`uv_identical=True`, `clipping_vertex_count=0`, `hat_overlap_triangles=0`).
- `DEFAULT_LAYER_RULES` / `resolve_layer_states`:
  - `outerwear == "worn"` -> `top` auto-resolves to `"compressed"`
  - `headwear == "worn"` -> `ear_acc` auto-resolves to `"compressed"` (soft ears fold outward & downward below hat brim)

## 4. Fast Incremental Single-Layer Reel Baking
- `garments/bake_layered_reels.py --only-layers <layer_id>` re-bakes only specified layer(s) against the existing `layered_reel.json`'s locked `z_near`/`z_far` (`[3.6717, 4.5229]`), updating manifest, `state_verification_report.json`, and comparison sheet in ~38s instead of ~340s.
- Live console: `web/layered.html` + `web/layered_player.js` loads `/assets/layered_reels/xiaoan_wardrobe_16/layered_reel.json` (13 independent layers, 6 presets, live `layer_rules` badges).
