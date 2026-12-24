---
title: Runtime Memory Benchmark & ONNX Arena Optimization
description: Measured RSS/peak memory for rameau-api, Chordino, Kim_Vocal_2.onnx,
  and CREPE; disabling ONNX CPU mem arena drops Kim_Vocal_2 peak from 2.6 GiB to 1.28
  GiB and post-run RSS from 2.46 GiB to 98 MiB.
date: '2026-12-24'
---

## Empirical Linux RSS / Peak Memory Benchmark (PVE `Antigravity`, 2026-12-24)

Measured via `/proc/self/status` (`VmRSS` / `VmHWM`) and `ru_maxrss`:

| Stage | Default ORT Arena (`True`) | `enable_cpu_mem_arena=False`, `enable_mem_pattern=False` |
| :--- | :---: | :---: |
| `rameau-api` idle (uvicorn + FastAPI + static SPA) | `57.6 MiB` RSS | `57.6 MiB` RSS |
| `rameau-worker` idle (core imports) | `35.4 MiB` RSS | `35.4 MiB` RSS |
| Fast mode (`Chordino` + `KeyAligner`, 15s WAV) | `238.0 MiB` RSS / `248.6 MiB` peak | `238.0 MiB` RSS / `248.6 MiB` peak |
| `Kim_Vocal_2.onnx` (15s / 1 chunk) | **`2461.4 MiB` RSS / `2636.8 MiB` peak** (held indefinitely!) | **`178.7 MiB` RSS / `1276.5 MiB` peak** (`97.6 MiB` after `del sess + gc.collect()`) |
| `crepe-tiny.onnx` + Quantizer (15s) | `+16.3 MiB` RSS | `+16.3 MiB` RSS |

### Root Cause & Fix
- Previously assumed `<400 MiB` peak in `mdx_vocal_sep_pve_setup.md`, which underestimated MDX-Net UNet activation memory under ONNX Runtime's default CPU memory arena.
- Setting `sess_options.enable_cpu_mem_arena = False` and `sess_options.enable_mem_pattern = False` in `engines/vocal_sep.py` (plus releasing the session after separation) cuts peak RAM from **2.6 GiB → 1.28 GiB** and drops idle post-run RSS from **2.46 GiB → ~98 MiB**.
- Target deployment host **CT 107 (`DepotShip`, `172.16.51.7`)** has 6 cores, 8 GiB RAM (`5.9 GiB` available), 56 GiB free disk, Docker `29.6.2`, Compose `v5.3.1`, Dockge `:5001`. Chosen host port: **`9517`**.
