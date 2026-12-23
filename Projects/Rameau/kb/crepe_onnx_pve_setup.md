---
title: CREPE ONNX Pitch Tracking & PVE LXC Threading Gotcha
description: Verified 1.9 MiB crepe-tiny.onnx tensor signature, onnxruntime setup,
  and PVE LXC intra_op_num_threads fix.
date: '2026-12-23'
---

## Lightweight CREPE ONNX Setup on PVE LXC

### Model & Signature
- **Weight**: `Scicom-intl/crepe-onnx` `crepe-tiny.onnx` (**1.9 MiB**), stored locally on PVE at `/root/Projects/Rameau/models/crepe-tiny.onnx` (gitignored & Mutagen-ignored via `models/`).
- **Runtime**: `onnxruntime>=1.20` (installed via `uv sync --extra audio`, zero TensorFlow / PyTorch).
- **Tensor Signature**:
  - Input: `frames`, shape `['frames', 1024]`, `tensor(float)` (16 kHz mono, 1024-sample centered windows, per-frame zero-mean/unit-std normalized).
  - Output: `salience`, shape `['frames', 360]`, `tensor(float)` (standard 360-bin 20-cent salience map starting at `1997.3794084376111` cents).

### PVE LXC Gotcha (`pthread_setaffinity_np`)
- In Proxmox LXC (`Antigravity`), default ONNX Runtime session creation logs `pthread_setaffinity_np failed ... error code: 22` unless thread counts are set explicitly.
- **Required Fix**: Always create sessions with explicit `SessionOptions`:
  ```python
  opts = ort.SessionOptions()
  opts.intra_op_num_threads = 4
  opts.inter_op_num_threads = 1
  ```
- Keep batch size modest (`256` frames) so peak memory stays well under 150 MiB on the 4 GiB LXC.
