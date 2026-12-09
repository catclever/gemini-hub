---
id: publish_v3_baseline_report_and_crosslinks_003
title: Publish SWE-bench v3 Baseline Report & Cross-Links in Duhem
status: completed
priority: medium
tags:
- report
- baseline
- docs
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# Publish SWE-bench v3 Baseline Report & Cross-Links in Duhem

## 变更概述
Publish structured v3 baseline report (`reports/2026-11_swe_bench_verified_v3_baseline.md`), add Baseline Benchmarks summary and Dalembert/EnginEdge links to `Duhem/README.md`, record `baseline_findings_2026_11.md` in Duhem KB, verify unit tests, and push to `origin/main`.

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论

- **质量与功能验证**:
  - 在最新 `origin/main`（`bc48692`，含 Layer 1 `duhem.forensics`）基础上发布 `reports/2026-11_swe_bench_verified_v3_baseline.md` 与 `README.md` 基线总表（涵盖 `deepseek-v4.1-flash` 12 题 `9/12=75.0%`、24 题 `17/24=70.8%`、`hy4` v3 `5/12=41.7%` 逐题对照及 `duhem-forensics` 离线分析入口，联动指向 `catclever/Dalembert` 与 `catclever/EnginEdge`）。
  - 离线全套单测：`python3 -m unittest discover -s tests -v` -> **`Ran 51 tests in 0.115s — OK`**；PVE `.venv/bin/duhem-forensics --help` -> `exit_code=0`。
- **交付与环境流向**:
  - `catclever/Duhem`（`origin/main`）已推送提交 **`9a51aea`**；PVE `/root/Projects/Duhem` 已通过 bundle 快进同步至 `9a51aea` 并重装 editable 包。
  - `Duhem` 知识库新增 [baseline_findings_2026_11.md](kb/baseline_findings_2026_11.md)，`git_status.md` 更新至 `9a51aea`。
