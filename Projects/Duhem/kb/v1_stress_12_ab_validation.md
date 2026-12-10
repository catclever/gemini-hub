---
title: v1_stress_12 A/B Validation & Token Scope Deduplication
description: v1_stress_12 A/B validation results (25.0% -> 41.7%), token scope deduplication
  fix, and Layer 3 follow-up findings
date: '2026-12-10'
---

# v1_stress_12 A/B Validation & Token Scope Deduplication

- **Treatment Run**: `runs/batches/probe_v1_stress_12_ds_l3_treatment` (`deepseek-v4.1-flash`, Dalembert `8eedd41`, EnginEdge `cdc1e65`, Modal `Billed Cost: $0.00`, `$0.77` starter credits).
- **Results (`v1_stress_12`)**: `3/12 (25.0%)` -> `5/12 (41.7%)` (`+16.7pp`), `INFRA_FAULT=0`, `P1=0`, `P5=0`.
  - Flips: `pylint-dev__pylint-7277` (`regression_trap` -> clean pass), `mwaskom__seaborn-3069` (`edit_oscillation_and_deadline` -> clean pass), `astropy__astropy-13236` (`reasoning_control_miss` -> `timeout_salvaged_pass`).
- **Token Telemetry Fix (`duhem/forensics/trace_parser.py`)**:
  - `Dalembert` emits both `scope="stage"` and `scope="workflow"` `[TOKEN_USAGE]` lines; summing both caused 2x inflation.
  - Updated `parse_token_usage` priority: `scope="workflow"` > per-stage `scope="stage"` > latest `scope="heartbeat"` > unscoped fallback.
  - Deduplicated `v1_stress_12` total: `8,079,518` tokens across `12/12` runs (`673,293.2` avg).
- **Follow-up Findings for Dalembert #022**:
  - Guard `SIBLING_REGRESSION_GATE` with `elapsed < 540.0s` (`django__django-13033` timed out after triggering it at `560.6s`).
  - Emit cumulative-in-stage `scope="heartbeat"` `[TOKEN_USAGE]` every 5 Stage 3 turns so timed-out runs retain full Stage 3 tokens.
