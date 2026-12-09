---
id: tune_swe_bench_stage_caps_and_prompts_008
title: 收紧 SWE-bench Locate/Reproduce 阶段轮次上限与早退提示词并重跑 Modal Canary
status: completed
priority: high
tags:
- swe-bench
- budget
- prompt-tuning
- canary
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 收紧 SWE-bench Locate/Reproduce 阶段轮次上限与早退提示词并重跑 Modal Canary

## 任务目标与背景
Tighten SweBenchWorkflow Stage 1 (:locate) and Stage 2 (:reproduce) turn caps to 6 and 5 turns respectively (while rolling all unused turns into Stage 3 :patch_and_verify), sharpen early-submission surgical prompts to prevent over-exploration timeouts, add official SWE-bench patch fallback in modal_canary.py, verify bundle exec rspec, deploy to Railway, and run Canary Run 2 on django__django-11099 (hy4).

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`bundle exec rspec` 全量单测通过 -> `100 examples, 0 failures`（0.06072s），验证 `LOCATE_MAX_CAP = 6`、`REPRODUCE_MAX_CAP = 5`、未用轮数结转至 `:patch_and_verify`（`40` / `38` / `39`）、超轮自动交接与早退提示词。
- **交付与环境流向**：
  - Commit SHA: `9b67091` (`perf(swe-bench): cap locate/reproduce stages at 6/5 turns and enforce surgical early handoff`, 3 files changed, 33 insertions, 25 deletions)
  - 远端推送：`https://github.com/catclever/Dalembert.git` `e368025..9b67091 main -> main`（触发 Railway 重新部署）
