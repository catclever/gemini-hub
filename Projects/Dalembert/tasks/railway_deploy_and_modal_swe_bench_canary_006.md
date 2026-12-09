---
id: railway_deploy_and_modal_swe_bench_canary_006
title: 部署 Railway dalembert-server 并执行 PVE Modal SWE-bench Hy4 零额外账单 Canary 验收
status: completed
priority: high
tags:
- railway
- modal
- canary
- hy4
- swe-bench
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 部署 Railway dalembert-server 并执行 PVE Modal SWE-bench Hy4 零额外账单 Canary 验收

## 任务目标与背景
Commit and push Dalembert changes to origin/main to trigger Railway deployment, verify public wss:// endpoint and HUB_AUTH_TOKEN handshake, then build and execute the 1-task Modal Sandbox Canary (django__django-11099, model hy4, --max-turns 45 --timeout 540, Modal timeout=600, cpu=2.0, memory=4096) strictly on PVE (/root/Projects/ruby_lab/Dalembert/benchmarks/swe_bench/modal_canary.py) with pre/post modal billing summary Billed Cost == $0.00 verification and clean official container test verification.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  1. Railway 公网端点 `wss://dalembert-production.up.railway.app` HTTP/1.1 WebSocket 握手 `101 Switching Protocols` 验证通过，三阶段 `ws_smoke_probe.py`（`default` + `hy4`）依次触发 `phase_change`（`locate` -> `reproduce` -> `patch_and_verify`）并返回 `{"type":"finished","result":"SMOKE_OK","status":"ok"}`。
  2. PVE Modal 1-Task Canary（`django__django-11099`, `--profile default --model hy4 --max-turns 45 --agent-timeout 540 --sandbox-timeout 600`）完整跑通三阶段闭环：
     - `phases_seen: ["locate", "reproduce", "patch_and_verify"]`，`cloud_osint_count: 0`（零云端搜索工具调用）。
     - 生成 901 字节最小补丁（将 `django/contrib/auth/validators.py` 中 `ASCIIUsernameValidator` 与 `UnicodeUsernameValidator` 正则从 `r'^[\w.@+-]+$'` 修复为 `r'\A[\w.@+-]+\Z'`）。
     - 干净官方验证容器（`ghcr.io/epoch-research/swe-bench.eval.x86_64.django__django-11099:latest`）应用 `model_patch` + 官方 `test_patch` 后执行 `runtests.py auth_tests.test_validators`：`Ran 22 tests in 0.055s — OK`（`exit_code: 0`、`FAIL_TO_PASS: 3/3`、`PASS_TO_PASS: 19/19`、`resolved: true`）。
  3. 零额外账单核验：Pre-Run `Metered Cost: 0.06 / Credits: -0.06 / Billed Cost: $0.00`；Post-Run `Metered Cost: 0.15 / Credits: -0.15 / Billed Cost: $0.00`（本次 Canary 消耗 `$0.09` 免费额度，实际账单 `$0.00`）。
- **交付与环境流向**：
  - Dalembert Commits：`070f6cf` -> `e368025` -> `9b67091` -> `4b19479`（已推送至 `origin/main` `https://github.com/catclever/Dalembert.git`，Railway 线上同步部署，PVE `/root/Projects/ruby_lab/Dalembert` 与本地 Mac 已同步至 `4b19479`）。
  - PVE 产物：`benchmarks/swe_bench/modal_canary.py`（已入库），运行报告与 `predictions.jsonl` 留存于 PVE `benchmarks/swe_bench/runs/django__django-11099/`（已 `.gitignore` 隔离）。
