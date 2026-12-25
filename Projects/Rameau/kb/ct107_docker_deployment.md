---
title: CT 107 Docker Compose Deployment & Update Flow
description: Always-on Docker Compose deployment on CT 107 (/opt/stacks/rameau/, port
  9517), measured idle RAM (~90 MiB total), update command, and env-manager tunnel
  on localhost:5217.
date: '2026-12-25'
---

## CT 107 Production Docker Compose Stack (`/opt/stacks/rameau/`)

- **Host**: PVE CT 107 (`DepotShip`, `172.16.51.7`), managed via Dockge (`:5001`).
- **Port**: `9517` (`http://172.16.51.7:9517/`), `restart: unless-stopped`.
- **Containers** (shared image `rameau:local`, `./data:/app/data`, `./models:/app/models:ro`):
  - `rameau-api`: `mem_limit: 512m` (idle ~`59 MiB`), serves API + `frontend/dist`.
  - `rameau-worker`: `mem_limit: 2g` (idle ~`31 MiB`; ORT CPU memory arena disabled in `engines/vocal_sep.py` so `Kim_Vocal_2.onnx` drops back to ~98 MiB after each job).
- **Update Flow** (after pushing to `catclever/Rameau` `main`):
  ```bash
  ssh pve 'pct exec 107 -- bash -c "cd /opt/stacks/rameau && git pull --ff-only origin main && docker compose up -d --build"'
  ```
- **Local Mac Microphone Access**: Start the registered `env-manager` service `tunnel` (`[Rameau] env-tunnel`: `ssh -N -L 127.0.0.1:5217:172.16.51.7:9517 pve`) and open `http://localhost:5217/`.
