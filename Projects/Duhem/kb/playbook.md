---
title: Duhem Operational Playbook
description: Standard operational commands for running Duhem offline unit tests, PVE
  Modal SWE-bench batches, zero-LLM re-evaluations, and Modal billing checks.
date: '2026-11-30'
---

# Duhem Operational Playbook

## 1. Offline Unit Tests (Zero Network / Stdlib Only)
Run from repository root (`/workspace/Duhem` or `/root/Projects/Duhem`):
```bash
python3 -m unittest discover -s tests -v
```

## 2. PVE Modal Batch & Re-Evaluation Commands
Run on `Antigravity` PVE (`/root/Projects/Duhem`):
```bash
cd /root/Projects/Duhem

# Stratified SWE-bench Verified batch run
PYTHONUNBUFFERED=1 .venv/bin/python -m duhem.swe_bench.modal_batch \
  --batch-name swe_verified_12repos_probe_s42 \
  --stratified --seed 42 --limit 12 --concurrency 2 \
  --profile default --model deepseek-v4.1-flash \
  --max-budget-usd 3.0

# Zero-LLM targeted re-evaluation over saved patches in runs/batches/<batch>
PYTHONUNBUFFERED=1 .venv/bin/python -m duhem.swe_bench.modal_batch \
  --batch-name swe_verified_24tasks_ds_s42 \
  --stratified --seed 42 --limit 24 --profile default --model deepseek-v4.1-flash \
  --re-eval --re-eval-instances psf__requests-5414 --max-budget-usd 1.0

# Verify Modal Billing Guardrail ($0.00 Billed Cost)
/root/.local/bin/modal billing summary
```
