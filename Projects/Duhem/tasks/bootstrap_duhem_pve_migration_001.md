---
id: bootstrap_duhem_pve_migration_001
title: Bootstrap Duhem Repository & Migrate SWE-bench Assets on PVE
status: completed
priority: high
tags:
- migration
- architecture
- swe-bench
- pve
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# Bootstrap Duhem Repository & Migrate SWE-bench Assets on PVE

## 任务目标与背景
Spin out `benchmarks/swe_bench` from `Dalembert` into independent Pure-Remote + PVE execution repository `Duhem` (`/root/Projects/Duhem`), restructure package under `duhem/swe_bench/` with `duhem/forensics/` and `duhem/probes/` scaffolding, migrate and verify `9.4MB` `runs/` historical trajectories and `.venv` on PVE, pass all unit tests, and create the initial baseline git commit on `main`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证**:
  - 离线标准库单测（复用 `dev` 沙箱单测指标）：`python3 -m unittest discover -s tests -v` -> **`Ran 39 tests in 0.086s — OK` (`39 passed, 0 failed, 0 errors`)**，涵盖原 37 项评测规范测试及新增 `duhem` 包结构与 `<repo_root>/runs` 默认路径对齐测试；`grep -rnE "benchmarks[./]swe_bench|ruby_lab/Dalembert" .` 残留为 `0`。
  - PVE 环境与轨迹迁移校验：`/root/Projects/Duhem/.venv`（CPython `3.12.14` + `uv`，`duhem==0.1.0`, `modal==1.6.4`, `pyarrow==26.0.1`）导入及 `.venv/bin/duhem-batch --help` / `.venv/bin/duhem-canary --help` 校验全部通过（`exit_code=0`）；历史轨迹库 `runs/` 共 **`380` 个文件（`9.4MB`）** 已 1:1 完整复制并通过文件数断言校验。
- **交付与环境流向**:
  - PVE 主仓 `Antigravity:/root/Projects/Duhem`（分支 `main`）已完成初始基线提交 **`50d9d1b`** (`50d9d1bae30c72fd8407b34039c185e814d9931e`, `13 files changed, 5468 insertions(+)`，`git status -sb` 全净，`.venv/` 与 `runs/` 已由 `.gitignore` 隔离)。
  - 集中式治理元数据 `~/.gemini/Projects/Duhem/`（`IRON_RULES.md`、`git_status.md`、`.vscode/settings.json`、`kb/modal_swe_bench_canary_sop.md`、`kb/playbook.md`）已初始化完成。

- GitHub 私有仓库 `catclever/Duhem`（`https://github.com/catclever/Duhem`）已从 PVE 创建并完成推送，`origin/main` 同步至基线提交 **`50d9d1b`**。

- GitHub 仓库可见性已调整为 **Public**（`https://github.com/catclever/Duhem`）。
