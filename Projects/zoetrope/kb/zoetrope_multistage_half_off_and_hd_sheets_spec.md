---
title: Zoetrope Multi-Stage Half-Off & HD Sheets Spec (#017)
description: Progressive multi-stage half-off states (top/bottom/outerwear), 2048x2048
  HD pure-skin + 15 HD garment sheets, state_sheet_override folded lining, and Skin
  Warm SSS shading (#017).
date: '2026-12-11'
---

# Zoetrope Multi-Stage Progressive Half-Off, HD Illustrated Sheets & Skin Warm SSS Spec (#017)

## 1. Progressive Multi-Stage Garment States (`garments/state_engine.py`)
All intermediate states are UV-invariant (`basis_uv_sha256 == state_uv_sha256`, `topology_identical=True`) and zero-clipping (`clipping_vertex_count=0`):
- **`top_puff_sleeve` (`top`)**: `worn` -> `collar_loose` (`disp=0.0568m`) -> `one_shoulder` (`disp=0.2731m`) -> `half_off` (`disp=0.3008m`) -> `compressed` (`disp=0.0652m`, auto-triggered when `outerwear == worn` and `top == worn`) -> `removed`.
- **`bottom_skirt_a_line` (`bottom`)**: `worn` -> `hem_lifted` (`disp=0.1390m`, reveals over-knee sock lace cuff via Reverse-Z depth) -> `half_off` (`disp=0.0877m`) -> `removed`.
- **`outerwear_cloak` (`outerwear`)**: `worn` -> `draped_loose` (`disp=0.0441m`) -> `half_off` (`disp=0.2940m`) -> `removed`.
- **`headwear_fox_ears` (`ear_acc`)**: `worn` -> `compressed` (`disp=0.1590m`, `hat_overlap_triangles=0`, auto-triggered when `headwear == worn`) -> `removed`.

## 2. HD Illustrated Sheet Pack (`sheets_hd/`) & `state_sheet_override` (`garments/hd_sheets.py`)
- **`layered_reel.json` (`schema_version=2.4`)** declares `sheet_packs` (`hd_illustrated` default-active, `procedural` legacy toggle) and per-state optional `state_sheet_override` (hot-swapping folded-lining artwork for `top:half_off`, `outerwear:half_off`, `bottom:half_off` while preserving live doodling & Oklab recolor).
- **2048×2048 Pure-Skin HD Sheet**: `sheets_hd/body_base_sheet_hd.png` (`pure_skin_body=True`, emerald-green anime eyes matching `xiaoan_cel_turnaround.jpg`, clavicle/shoulder/knee/knuckle anatomical blush) + `body_base_surface_hd.png` (`512×512`, R=roughness, G=warm_sss, B=spec_sheen).
- **15× 1024×1024 HD Garment/Accessory Sheets + 3× Folded-Lining Override Pairs**.

## 3. Skin Warm SSS Shading (`web/layered_player.js`)
- `body_base` applies warm rosy/peach subsurface shadow ramp (`uSkinWarmSSS`, toggleable in UI) using `aux` AO + `surface_map.g` SSS mask, strictly avoiding Sobel normal darkening on face/skin (zero smoky face).
- Preserves all WebGL2 lossless invariants (`UNPACK_PREMULTIPLY_ALPHA_WEBGL=false`, `premultipliedAlpha:'none'`, `NEAREST` atlas filtering, 16-bit Reverse-Z depth `z=[3.6717, 4.5229]`).
