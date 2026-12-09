---
title: Modal SWE-bench Canary & 12-Repo Batch Runner SOP
description: SOP and verified architectural constraints for Dalembert x EnginEdge
  SWE-bench Modal Canary & Multi-Repo Batch Runner (anti-leakage git scrubbing, default
  psf/requests eval network whitelist with --strict-offline-eval override, test_patch
  isolation, Astropy pytest compatibility, 120-turn budget, zero-LLM --re-eval, and
  billing circuit breaker).
date: '2026-11-28'
---

# Modal SWE-bench Canary & Multi-Repo Batch Runner SOP

## 1. Host & Billing Guardrails
- **Modal Cloud Execution**: Never install `modal` on Mac. Trigger `modal_canary.py` and `modal_batch.py` from PVE (`/root/Projects/ruby_lab/Dalembert/benchmarks/swe_bench/.venv/bin/python`) where `/root/.local/bin/modal` (`catclever` profile) and `/root/Projects/EnginEdge/target/release/enginedge` reside; 100% of Solver and Evaluation containers run on **Modal Cloud Sandboxes** (`cpu=2.0, memory=4096MB`).
- **Billing Circuit Breaker (`BillingCircuitBreaker`)**:
  - Checks `modal billing summary` pre-batch, pre-dispatch per instance (under lock), and post-batch.
  - Immediately halts dispatching new instances if `Billed Cost > $0.00` OR `metered_delta_usd >= max_budget_usd` (default `$5.00` out of Starter `$30.00/mo` free credits; 12 tasks typically consume `~$0.60-$0.75` metered / `$0.00` billed).

## 2. Container Isolation, Anti-Leakage & Patch Evaluation (`modal_canary.py` / `eval_specs.py`)
- **Solver Baseline Normalization (`normalize_solver_git_baseline`)**:
  - Commits any pre-baked container offline tweaks (`tox.ini`, `setup.py`) onto detached HEAD as `"container-env-baseline"`, runs `git clean -fd`, and scrubs all git remotes, branches, tags, reflogs, and unreachable objects (`git gc --prune=now --quiet`).
  - For `astropy/astropy`, `solve_script` exports `SETUPTOOLS_USE_DISTUTILS=stdlib` so Solver's plain `pytest` invocations collect cleanly without hitting `setuptools==68.0.0` `LooseVersion` `DeprecationWarning` exceptions.
- **Timeout Headroom & Patch Salvage**:
  - Default parameters: `--max-turns 120`, `--agent-timeout 720`, `--sandbox-timeout 900` (`effective_sandbox_timeout = max(sandbox_timeout, agent_timeout + 180)`, `solve_exec_timeout = agent_timeout + 60`).
  - Even if `enginedge` times out (`rc=124`), `execute_instance` catches the exec timeout and still harvests `git -C /testbed diff` for evaluation.
- **Clean Evaluation Sandbox (`evaluate_patch` / `build_eval_script`)**:
  - Applies `/tmp/model.patch`, isolates and resets ONLY files touched by `test_patch` (`extract_patch_target_paths` -> `git checkout HEAD -- "$p"` / `rm -f -- "$p"`, never global `git checkout -f` so container baseline tweaks stay intact), then applies `/tmp/test.patch`.
  - **Repository-Aware Network Whitelist (`DEFAULT_EVAL_NETWORK_REPOS`)**: Clean Evaluation runs strictly AFTER the Solver Sandbox has exited (zero data-leakage risk). By default, `psf/requests` runs with `block_network=False` (needed for `TestTimeout` blackhole-IP tests like `psf__requests-5414` which otherwise hit immediate `ENETUNREACH`), while all other 11 SWE-bench repositories remain strictly offline (`block_network=True`). Pass `--strict-offline-eval` or `--allow-network-repos ""` to force all 12 repositories strictly offline; pass `--allow-eval-network` to allow network for all repositories.
  - **Astropy Evaluation Command**: `eval_specs.build_eval_command` emits `-o addopts= -p no:cacheprovider -W ignore::DeprecationWarning` for `astropy/astropy` so `setup.cfg`'s `addopts = -p no:warnings` does not disable `DeprecationWarning` suppression during collection.
  - **Zero-LLM Re-Evaluation (`--re-eval` / `--eval-only`)**: Re-runs ONLY Clean Evaluation Sandboxes over saved `instances/<iid>/model.patch` at `0` LLM cost, using `--re-eval-instances <ids>` to update a targeted subset while preserving sibling instances in `REPORT.md`, `batch_summary.json`, and `predictions.jsonl`.

## 3. Cloud Hub & 3-Stage State Machine (`Dalembert`)
- `Dalembert::Agent` wraps `@llm` with exponential backoff retry (`DEFAULT_LLM_MAX_RETRIES = 5`, `[2.0, 5.0, 12.0, 25.0, 45.0]`) for transient `429 / 5xx / Timeout` errors underneath `SweBenchWorkflow`'s turn counter.
- `Dalembert::Workflows::SweBenchWorkflow`: `DEFAULT_MAX_TURNS = 120`, `LOCATE_MAX_CAP = 6`, `REPRODUCE_MAX_CAP = 5` (unused budget rolls directly into Stage 3 `:patch_and_verify`).

## 4. Standard Multi-Repo Stratified Batch & Re-Eval Commands
```bash
cd /root/Projects/ruby_lab/Dalembert/benchmarks/swe_bench

# Standard stratified run (defaults: max-turns=120, agent-timeout=720, sandbox-timeout=900, eval network whitelisted only for psf/requests)
PYTHONUNBUFFERED=1 .venv/bin/python modal_batch.py \
  --batch-name swe_verified_24tasks_ds_s42 \
  --stratified --seed 42 --limit 24 --concurrency 2 \
  --profile default --model deepseek-v4.1-flash \
  --max-budget-usd 3.0

# Zero-LLM targeted re-evaluation (preserves all other instances in batch)
PYTHONUNBUFFERED=1 .venv/bin/python modal_batch.py \
  --batch-name swe_verified_24tasks_ds_s42 \
  --stratified --seed 42 --limit 24 --profile default --model deepseek-v4.1-flash \
  --re-eval --re-eval-instances psf__requests-5414 --max-budget-usd 1.0
```
