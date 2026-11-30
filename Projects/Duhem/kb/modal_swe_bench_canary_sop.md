---
title: Modal SWE-bench Canary & Multi-Repo Batch Runner SOP
description: SOP and verified architectural constraints for Duhem SWE-bench Modal
  Canary & Multi-Repo Batch Runner on PVE (anti-leakage git scrubbing, psf/requests
  eval network whitelist, test_patch isolation, Astropy pytest compatibility, 120-turn
  budget, zero-LLM --re-eval, and $0.00 billing circuit breaker).
date: '2026-11-30'
---

# Modal SWE-bench Canary & Multi-Repo Batch Runner SOP (Duhem)

## 1. Host & Billing Guardrails
- **Modal Cloud Execution**: Never install `modal` on Mac. Trigger `duhem.swe_bench.modal_canary` and `duhem.swe_bench.modal_batch` on PVE (`/root/Projects/Duhem/.venv/bin/python`) where `/root/.local/bin/modal` (`catclever` profile), `/root/Projects/EnginEdge/target/release/enginedge`, and `/root/Projects/Duhem/runs/` reside; 100% of Solver and Evaluation containers run on **Modal Cloud Sandboxes** (`cpu=2.0, memory=4096MB`).
- **Billing Circuit Breaker (`BillingCircuitBreaker`)**:
  - Checks `modal billing summary` pre-batch, pre-dispatch per instance (under lock), and post-batch.
  - Immediately halts dispatching new instances if `Billed Cost > $0.00` OR `metered_delta_usd >= max_budget_usd` (default `$5.00` out of Starter `$30.00/mo` free credits).

## 2. Container Isolation, Anti-Leakage & Patch Evaluation (`duhem/swe_bench/`)
- **Solver Baseline Normalization (`normalize_solver_git_baseline`)**:
  - Commits any pre-baked container offline tweaks (`tox.ini`, `setup.py`) onto detached HEAD as `"container-env-baseline"`, runs `git clean -fd`, and scrubs all git remotes, branches, tags, reflogs, and unreachable objects (`git gc --prune=now --quiet`).
  - For `astropy/astropy`, `solve_script` exports `SETUPTOOLS_USE_DISTUTILS=stdlib` so Solver's plain `pytest` invocations collect cleanly without hitting `setuptools==68.0.0` `LooseVersion` `DeprecationWarning` exceptions.
- **Timeout Headroom & Patch Salvage**:
  - Default parameters: `--max-turns 120`, `--agent-timeout 720`, `--sandbox-timeout 900` (`effective_sandbox_timeout = max(sandbox_timeout, agent_timeout + 180)`, `solve_exec_timeout = agent_timeout + 60`).
  - Even if `enginedge` times out (`rc=124`), `execute_instance` catches the exec timeout and still harvests `git -C /testbed diff` for evaluation.
- **Clean Evaluation Sandbox (`evaluate_patch` / `build_eval_script`)**:
  - Applies `/tmp/model.patch`, isolates and resets ONLY files touched by `test_patch` (`extract_patch_target_paths` -> `git checkout HEAD -- "$p"` / `rm -f -- "$p"`), then applies `/tmp/test.patch`.
  - **Repository-Aware Network Whitelist (`DEFAULT_EVAL_NETWORK_REPOS`)**: Clean Evaluation runs strictly AFTER the Solver Sandbox has exited. By default, `psf/requests` runs with `block_network=False` (needed for `TestTimeout` blackhole-IP tests like `psf__requests-5414`), while all other 11 SWE-bench repositories remain strictly offline (`block_network=True`). Pass `--strict-offline-eval` or `--allow-network-repos ""` to force all 12 repositories strictly offline.
  - **Astropy Evaluation Command**: `eval_specs.build_eval_command` emits `-o addopts= -p no:cacheprovider -W ignore::DeprecationWarning` for `astropy/astropy`.
  - **Zero-LLM Re-Evaluation (`--re-eval` / `--eval-only`)**: Re-runs ONLY Clean Evaluation Sandboxes over saved `instances/<iid>/model.patch` under `/root/Projects/Duhem/runs/` at `0` LLM cost, using `--re-eval-instances <ids>` to update targeted subsets while preserving sibling instances.
