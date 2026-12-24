---
title: Rameau PVE Build, Runtime & Pipeline Playbook
description: Reusable PVE build, test, single-port FastAPI+SPA hosting, worker launch
  commands, and pipeline asset conventions for Rameau.
date: '2026-12-24'
---

## Rameau PVE Build, Test & Runtime Playbook

### 1. Backend Verification (PVE `/root/Projects/Rameau/backend`)
```bash
cd /root/Projects/Rameau/backend
/root/.local/bin/uv run pytest
/root/.local/bin/uv run ruff check src tests
```

### 2. Frontend Type-Check & Production Build (PVE `/root/Projects/Rameau/frontend`, Node 22 via `mise`)
```bash
export PATH="/root/.local/share/mise/installs/node/22/bin:$PATH"
cd /root/Projects/Rameau/frontend
npx tsc --noEmit && npm run build
```
- Build output lands in `frontend/dist/` (gitignored & Mutagen-ignored) and is automatically served on the same port by FastAPI (`RAMEAU_FRONTEND_DIST_DIR`, default `../frontend/dist`) without intercepting `/api/*` 404 routes.
- Dev mode proxy: `npm run dev -- --host 0.0.0.0` proxies `/api` to `VITE_API_PROXY_TARGET` (default `http://127.0.0.1:8000`).

### 3. Single-Port Production Server & Worker (PVE, On-Demand)
Run two processes on PVE (`0.0.0.0:8000` for LAN browser access from Mac):
```bash
# API + Static SPA Workbench
cd /root/Projects/Rameau/backend && /root/.local/bin/uv run uvicorn rameau.main:app --host 0.0.0.0 --port 8000

# SQLite WAL Zero-Redis Background Worker
cd /root/Projects/Rameau/backend && /root/.local/bin/uv run rameau-worker
```

### 4. Pipeline & Asset Conventions
- **Default Fast Mode (`analyze_audio`, `extract_vocals=False`)**: `lx://<source>/<track_id>` (freshly resolved via CT 107, caching `lyrics_lrc`) → `normalized_wav` → Chordino + KeyAligner → `chords_json` (~7–8s on PVE).
- **On-Demand Vocal & Jianpu Extraction (`POST /api/v1/songs/{id}/extract-vocals` -> `extract_vocals_and_melody`)**: `Kim_Vocal_2.onnx` (`stem_vocals`, `stem_instrumental`) → `crepe-tiny.onnx` (`vocal_pitch_npy`) → `segment_pitch_contour` (`melody_notes_json`). Enrichment failures never revert an already-`ready` song to `failed`.
- **Microphone Capture Note**: Browsers restrict `navigator.mediaDevices.getUserMedia` on non-HTTPS LAN origins; users can either access via SSH port-forward (`http://localhost:8000`) / HTTPS for direct mic recording, or upload local vocal audio directly in `VocalRecorder`.
