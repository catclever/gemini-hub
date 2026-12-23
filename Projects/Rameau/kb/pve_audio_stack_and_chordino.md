---
title: PVE Audio Stack & Chordino Setup Recipe
description: Verified PVE Python 3.11 + ffmpeg + uv extra-build-dependencies recipe
  for vamp==1.1.0 and chord-extractor (Chordino) on 4GB LXC.
date: '2026-12-23'
---

## PVE Audio Stack & Chordino Recipe (Debian Trixie / i7-1165G7 / 4GB RAM)

### System Packages (PVE)
- `apt-get install -y ffmpeg build-essential` (`libsndfile1` is preinstalled).
- Note: `Antigravity` LXC currently has **4.0 GiB RAM** and **no `/dev/dri` passthrough**. Avoid TensorFlow and full PyTorch; stick to CPU DSP (`chord-extractor`/librosa) and lightweight `onnxruntime` (<150 MB RAM).

### Python & `uv` Pinning (`backend/`)
- Pin Python to **3.11** (`backend/.python-version` = `3.11`, `requires-python = ">=3.11,<3.12"`) because PyPI `chord-extractor==0.1.3` hard-caps `python_requires <3.12`.
- Declare `[tool.uv.extra-build-dependencies]` in `backend/pyproject.toml`:
  ```toml
  [tool.uv.extra-build-dependencies]
  vamp = ["numpy>=1.26,<2.0", "setuptools"]
  ```
  Without this, `vamp==1.1.0` fails isolated wheel builds with `ModuleNotFoundError: No module named 'numpy'`.
- Pin `"setuptools>=70,<81"` in `[project.optional-dependencies] audio` because `chord_extractor/extractors/chordino.py` imports `pkg_resources.resource_filename` (removed in setuptools 81+).
- Verified command on PVE: `cd /root/Projects/Rameau/backend && /root/.local/bin/uv sync --extra audio` builds `vamp==1.1.0` and runs `Chordino().extract(...)` out of the box without manual `VAMP_PATH` hacks.
