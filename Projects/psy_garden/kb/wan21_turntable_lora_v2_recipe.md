---
title: Wan2.1-I2V-14B Botanical 360° Turntable LoRA V2 Recipe
description: 'Phase 2 V2 training & inference recipe: 60 pot-free 49F plants, unentangled
  captions, dim=alpha=32, flow_shift=3.0, pure BF16 Stage 3, ep20 winner and border_only
  white-flower keying.'
date: '2026-12-04'
---

# Wan2.1-I2V-14B Botanical 360° Turntable LoRA V2 Recipe

## Core Design Fixes Over V1
1. **Unentangled Captioning & Negative Prompts**: Remove shared style tokens (`3d_npr_render`) from BOTH training captions and inference `--negative_prompt`. In V1, overlapping tags caused `CFG=6.0` negative guidance to cancel LoRA motion. Keep captions motion-centric with trigger token `psygarden_orbit360cw` (`smooth steady clockwise 360 degree turntable rotation in place, constant scale, fixed camera angle, pure white background`), and add `potted plant, flower pot, flowerpot` to `--negative_prompt` alongside pot-free training renders.
2. **49-Frame Clip Density & Rank**: Training on `49` frames (`4N+1` @ 16 fps) doubles per-frame angular velocity (~`7.35°/frame`) vs 81 frames (~`4.44°/frame`) while halving A100 step time (`11.78s/it` vs `22.10s/it`). Set `network_dim=32, network_alpha=32` (2× V1 adapter strength), `lr=2e-4`, `warmup_steps=60`, `discrete_flow_shift=3.0`, `1,500` gradient steps (`60` videos × `25` epochs).
3. **Dataset Mix (60 Pot-Free Variants)**: Render with [phase2_v2_build_dataset.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase2_v2_build_dataset.py) across 6 archetypes with axisymmetric cacti boosted to 20% (`12` canopy trees, `10` mound bushes, `9` slender flowers, `9` rosette, `8` carpet cushions, `12` ribbed cacti).
4. **Pure BF16 Stage 3 Inference + White-Petal Keying**: Always run Stage 3 inference in pure `bf16` (with `patch_musubi_bf16_lora_memory()` when `blocks_to_swap > 0`), never unscaled `--fp8`. When slicing white-flowered species (e.g., `plant_0177`) with [build_video_turntable_atlas.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/build_video_turntable_atlas.py), pass `--key-mode border_only` instead of `pockets` so enclosed white petals are not keyed out.

## Empirical Checkpoint Selection (Task #065 V2, Dec 2026)
- **Production Winner (`ep20`)**: `psygarden_orbit360cw_v2-000020.safetensors` (`1,200` steps) achieved zero reversals (`rev=0`), zero stalls (`stall=0`), and low speed CV across all 3 held-out blind tests:
  - `plant_0134` (Ginkgo): `w90/w0=0.929`, `net_dx=-396.0`, `speed_cv=0.095`, `cut=1.19`, `seam=22.508`, `rx_amp=0.85px`.
  - `plant_0050` (Golden Barrel Cactus): `w90/w0=0.987`, `net_dx=-352.78`, `speed_cv=0.201`, `cut=1.08`, `seam=28.05`, `rx_amp=1.07px` (zero flower-pot hallucination).
  - `plant_0177` (Datura stramonium, unseen): `w90/w0=0.972`, `net_dx=-724.80`, `speed_cv=0.106`, `cut=1.19`, `seam=29.129`, `rx_amp=2.67px`.
- Under-trained `ep10` zoomed in on unseen `plant_0177` (`w90/w0=1.139`); `ep15` retained `rev=1` on symmetric cactus `0050`; `ep25` showed higher `speed_cv` on `0050` (`0.457`) and `0134` (`0.183`).
