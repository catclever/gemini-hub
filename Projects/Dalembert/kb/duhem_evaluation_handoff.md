---
title: Duhem Evaluation Lab Spin-Out & Repository Boundary
description: Documents the spin-out of benchmarks/swe_bench into catclever/Duhem and
  the clean Ruby-vs-Python architectural boundary between Dalembert and Duhem.
date: '2026-12-09'
---

# Duhem Evaluation Lab Spin-Out & Repository Boundary

- **Spin-Out Status**: The former `benchmarks/swe_bench/` Python/Modal harness and the `9.4MB` (`380` files) `runs/` trajectory archive were migrated to standalone public repository `catclever/Duhem` (`https://github.com/catclever/Duhem`, PVE execution host `/root/Projects/Duhem`), and `benchmarks/` was removed from `Dalembert`.
- **Integration Boundary**:
  - **`Dalembert`** (Ruby Gem + Railway Cloud WebSocket Brain): Pure Ruby codebase; future evaluation-driven upgrades target structured WS `token_usage` telemetry and Layer 3 runtime guardrails inside `Dalembert::Workflows::SweBenchWorkflow`.
  - **`Duhem`** (Python + `uv` + Modal on PVE): Owns SWE-bench Verified sandboxes (`duhem.swe_bench`), Layer 1 offline trajectory forensics (`duhem.forensics`), Layer 2 curated probes (`duhem.probes`), and versioned baseline reports (`reports/2026-11_swe_bench_verified_v3_baseline.md`).
