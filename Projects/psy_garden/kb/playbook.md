---
title: PsyGarden Operational Playbook
description: Verified operational procedures for PVE branch sync, concurrent candidate
  batch ingestion, manifest generation, AI botanical enrichment, and preview server
  launch.
date: '2026-11-17'
---

## Verified Operational Procedures & Commands

### 1. PVE Remote Branch Sync & Mutagen Flush
When syncing a GitHub PR branch to the PVE compute engine (`Antigravity`) and aligning local Mutagen:
```bash
git fetch https://github.com/catclever/psy_garden.git <branch_name>:refs/heads/<local_ref>
git push Antigravity:/root/Projects/psy_garden refs/heads/<local_ref>:refs/heads/<branch_name>
ssh Antigravity "cd /root/Projects/psy_garden && git checkout <branch_name>"
mutagen sync flush psy-garden
```

### 2. Concurrent Candidate Batch Ingestion & Manifest Generation
Scans `tools/candidates/`, removes broken symlinks, quarantines Wikipedia draft placeholders (`bad_backgrounds/`), slices candidates concurrently (`ProcessPoolExecutor`), enriches with AI botany (`ThreadPoolExecutor`), archives originals to `candidates/processed/`, and writes `src/assets/plants/manifest.json`:
```bash
ssh Antigravity "cd /root/Projects/psy_garden && tools/.venv/bin/python tools/batch_ingest_all_candidates.py --slice-workers 6 --ai-workers 8"
```
To regenerate `src/assets/plants/manifest.json` standalone:
```bash
ssh Antigravity "cd /root/Projects/psy_garden && tools/.venv/bin/python tools/generate_plant_manifest.py"
```

### 3. Batch Botanical AI Re-Enrichment (Existing Assets)
Batch generation/refresh of stem `root_width`, 2.5D isometric ground ellipse projection, and LLM asset enrichment (auto-skips already-succeeded assets unless `--force-ai` is passed):
```bash
ssh Antigravity "cd /root/Projects/psy_garden && tools/.venv/bin/python tools/batch_generate_footprint_and_ai.py"
```

### 4. Start / Restart PVE Preview Services (`18087` Studio + `18088` Web)
```bash
ssh Antigravity "antiverse-run --name '[psy_garden] env' --cwd /root/Projects/psy_garden --force -- ./start_services.sh"
```

### 5. Remote Git Deployment
```bash
ssh Antigravity "cd /root/Projects/psy_garden && git add -A && git commit -m '<commit_message>' && git push origin main"
```
