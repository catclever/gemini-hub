---
title: Basic Pitch ONNX Polyphonic Transcription on PVE
description: Verified 226 KB Spotify basic_pitch_nmp.onnx tensor signature (output
  name mapping :2=onset, :1=note, :0=contour), 22050 Hz overlap windowing, and ORT
  memory options on PVE.
date: '2026-12-25'
---

# Basic Pitch ONNX Polyphonic Transcription on PVE

## Model Weight & Runtime
- **Weight**: Spotify official `basic_pitch` ONNX model (`nmp.onnx`), stored at `/root/Projects/Rameau/models/basic_pitch_nmp.onnx` on PVE `Antigravity` and `/opt/stacks/rameau/models/basic_pitch_nmp.onnx` on CT 107 (`226 KB`, gitignored & Mutagen-ignored via `models/`).
- **Dependencies**: Pure `onnxruntime` + `numpy` + `scipy` + `librosa`/`soundfile` (`float32`). **Zero PyTorch / TensorFlow / `basic-pitch` PyPI package required.**
- **Mandatory ORT SessionOptions** (PVE LXC & CT 107 memory discipline):
  - `intra_op_num_threads = settings.onnx_intra_threads` (default `4`)
  - `inter_op_num_threads = 1`
  - `enable_cpu_mem_arena = False`
  - `enable_mem_pattern = False`
  - Always call `close()` + `gc.collect()` after inference.

## Empirically Verified Tensor Contract (440 Hz / A4 = MIDI 69 sine test, 2026-12-25)
- **Input**: `serving_default_input_2:0`, `float32`, shape `[batch, 43844, 1]` (`22050 Hz` mono audio window = `43844` samples ≈ `1.988 s`).
- **Outputs** (CRITICAL: `sess.get_outputs()` order is `:2, :1, :0` — **always resolve by output name**, never positional index!):
  - `StatefulPartitionedCall:2`: shape `[batch, 172, 88]` — **`onset` posterior** (sharp spike at attack; 440 Hz test peaked at `bin 48` = `MIDI 69`, `max=0.7517`, `5` frames > 0.3).
  - `StatefulPartitionedCall:1`: shape `[batch, 172, 88]` — **`note` (frame activation) posterior** (sustained across tone; 440 Hz test peaked at `bin 48` = `MIDI 69`, `max=0.7765`, `mean_mid=0.6158`, `89` frames > 0.3 spanning `0.28s–1.30s`).
  - `StatefulPartitionedCall:0`: shape `[batch, 172, 264]` — **`contour` posterior** (3 bins/semitone × 88 keys).
- **MIDI & Frame Mapping**:
  - `MIDI_OFFSET = 21` (`A0` = bin 0, `A4 / MIDI 69` = bin 48, `C8 / MIDI 108` = bin 87).
  - `FFT_HOP = 256`, `ANNOT_N_FRAMES = 172`, `N_OVERLAPPING_FRAMES = 30`, `OVERLAP_LEN = 30 * 256 = 7680`, `HOP_SIZE = 43844 - 7680 = 36164`.
  - Frame rate: `22050 / 256 ≈ 86.1328 Hz` (`~11.61 ms/frame`). Pad `OVERLAP_LEN // 2 = 3840` zeros at start; drop `15` edge frames on each side when stitching consecutive windows.
