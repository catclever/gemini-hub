---
title: Rameau Architecture & PVE-Native Topology
description: 'Rameau PVE-Native topology, GitHub public repo, #722F37 burgundy theme,
  FastAPI + uv + SQLite zero-Redis worker backend architecture.'
date: '2026-12-23'
---

## Environment Topology
- **Mode**: `PVE-Native`
- **PVE Host / Path**: `Antigravity` (`/root/Projects/Rameau`, Intel i7-1165G7 + Iris Xe iGPU via OpenVINO `/dev/dri`)
- **Local Mac Mirror**: `/Users/kael/Projects/Rameau` (Thin-Client Editor via `mutagen.yml`, `two-way-resolved`; **NO** local `git init`)
- **Remote GitHub**: `https://github.com/catclever/Rameau` (Public)
- **Theme Color**: `#722F37` (勃艮第酒红 / Burgundy)
- **Git Auth Note**: PVE `/root/.config/gh/hosts.yml` token is expired; PVE pushes via SSH (`git@github.com:catclever/Rameau.git`), while `gh` works on Mac.

## Backend Architecture (`backend/`)
- Python 3.11+ managed by `uv`, standard `src/` layout (`backend/src/rameau/`).
- FastAPI web server + standalone polling worker (`uv run rameau-worker`).
- **Zero Redis Policy**: SQLite (`WAL` mode, `foreign_keys=ON`) persistent `jobs` table with atomic job claiming (`BEGIN IMMEDIATE`) and lease-based stale-job recovery.
- **Engine Layer (`src/rameau/engines/`)**: Lazy-imported adapters for Demucs v4 (OpenVINO), Chordino, Basic Pitch (ONNX+OpenVINO), CREPE (ONNX+OpenVINO), Quantizer, Key & Vocal Alignment (Krumhansl-Schmuckler + Subsequence DTW), and Exporter (`music21` + `pyrubberband` + `.cho`).

## Scope & Deferred Items
- `frontend/` (pure-client Web workbench with `Tonal.js`, `Wavesurfer.js`, `OSMD`, `SVGuitar`, `Tone.js`) is deferred until backend API contracts stabilize.
- Runtime audio artifacts (`data/`) and model weights stay strictly on PVE (ignored by both `.gitignore` and `mutagen.yml`).
