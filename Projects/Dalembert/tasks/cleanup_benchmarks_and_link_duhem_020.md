---
id: cleanup_benchmarks_and_link_duhem_020
title: Remove Legacy benchmarks/ & Link Duhem Benchmarks in Dalembert READMEs
status: completed
priority: medium
tags:
- cleanup
- docs
- duhem
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# Remove Legacy benchmarks/ & Link Duhem Benchmarks in Dalembert READMEs

## 任务目标与背景
Remove legacy `benchmarks/` directory and ignore entries from `Dalembert` now that `catclever/Duhem` is published, add concise SWE-bench Verified Benchmarks card (`75.0%` 9/12 & `70.8%` 17/24 `deepseek-v4.1-flash`) linking to `catclever/Duhem` in `README.md`, `README.en.md`, and `README.zh-CN.md`, verify `bundle exec rspec`, and push to `origin/main`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证**:
  - 移除遗留 `benchmarks/swe_bench/`（6 个文件、`-5,213` 行）及 `.dockerignore` / `.gitignore` 冗余条目；更新三语 README（[README.md](README.md)、[README.en.md](README.en.md)、[README.zh-CN.md](README.zh-CN.md)），精简展示 `deepseek-v4.1-flash` `75.0% (9/12)` / `70.8% (17/24)` 战绩并指向独立评测仓 `https://github.com/catclever/Duhem`。
  - Ruby 核心单测：`bundle exec rspec` -> **`106 examples, 0 failures`**（`0.07066s`）。
- **交付与环境流向**:
  - `catclever/Dalembert`（`origin/main`）已推送提交 **`04ec92a`**；知识库新增 [duhem_evaluation_handoff.md](kb/duhem_evaluation_handoff.md)。
