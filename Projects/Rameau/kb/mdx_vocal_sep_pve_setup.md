---
title: MDX-Net ONNX Vocal Separation (Kim_Vocal_2) on PVE
description: Verified 64 MiB Kim_Vocal_2.onnx STFT/ISTFT contract, edge-trimmed chunking,
  and 4.94s/chunk CPU speed on PVE 4GB LXC.
date: '2026-12-24'
---

## Lightweight ONNX Vocal Separation (`Kim_Vocal_2.onnx`) on PVE LXC

### Verified Model & Performance
- **Weight**: `Kim_Vocal_2.onnx` (**64 MiB**), downloaded to `/root/Projects/Rameau/models/Kim_Vocal_2.onnx` (gitignored & Mutagen-ignored via `models/`).
- **Runtime**: Reuses existing `onnxruntime` + `librosa` + `scipy` + `soundfile` (**zero PyTorch**; peak RAM < 400 MiB on 4 GiB LXC).
- **Verified ONNX Signature**:
  - Input: `input`, shape `['batch_size', 4, 3072, 256]`, `tensor(float)`
  - Output: `output`, shape `['batch_size', 4, 3072, 256]`, `tensor(float)`
- **PVE CPU Speed**: **4.94s per ~5.92s stereo chunk** (faster than real time on i7-1165G7 CPU with `intra_op_num_threads=4`, `inter_op_num_threads=1`).

### Exact STFT / ISTFT Parameters (`Kim_Vocal_2.onnx`)
- `sample_rate = 44100` (2-channel stereo)
- `n_fft = 7680` (3841 freq bins, cropped to `dim_f = 3072`, zero-padded back to 3841 on iSTFT)
- `hop_length = 1024`, `dim_t = 256`, `chunk_size = 1024 * 255 = 261120` samples
- `compensate = 1.009` (vocals output scaling; `instrumental = mix - vocals`)
- **Window**: periodic Hann (`scipy.signal.windows.hann(7680, sym=False)`), `center=True`.
- **Chunking**: pad `trim = n_fft // 2 = 3840` samples on each edge, step by `gen_size = chunk_size - 2 * trim = 253440`, discard `trim` samples on each reconstructed chunk boundary to eliminate seam clicks.
