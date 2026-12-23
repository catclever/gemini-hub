---
id: init_rameau_project_scaffold_003
title: 初始化 Rameau PVE-Native 项目骨架与公开仓库
status: completed
priority: high
tags:
- scaffold
- pve-native
- backend
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# 初始化 Rameau PVE-Native 项目骨架与公开仓库

## 任务目标与背景
按 PVE-Native 拓扑初始化 Rameau 工程骨架：
- 集中式元数据（IRON_RULES.md、git_status.md、kb/、.vscode/settings.json 归档）
- 项目根目录（README.md、.gitignore、mutagen.yml、docs/）
- backend/（FastAPI + Python uv + SQLite 持久化任务队列 + 独立 Worker + 引擎接口占位 + pytest 单元测试）
- 启用 Mutagen 双向同步至 Antigravity:/root/Projects/Rameau
- 在 PVE 初始化 Git 仓库，创建公开 GitHub 仓库 catclever/Rameau 并推送初始提交
- 在 PVE 上验证 uv sync 与 pytest 通过

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `python3 -m compileall -q backend/src backend/tests` → exit 0（22 个后端骨架文件全部编译通过，全部 8 个引擎适配器零重型依赖导入）。
   - PVE `cd /root/Projects/Rameau/backend && /root/.local/bin/uv sync && /root/.local/bin/uv run pytest -v` → `9 passed, 2 warnings in 0.76s`（覆盖 `/api/v1/health`、ChordPro 解析与入库、音频入库原子入队、FIFO 抢占防重复消费、完成/失败状态流转、租约超时恢复与 `Worker.run_once()`）。
   - PVE `/root/.local/bin/uv run ruff check --fix src tests && /root/.local/bin/uv run ruff check src tests` → `Found 13 errors (13 fixed, 0 remaining). All checks passed!`
2. **交付与环境流向**：
   - Mutagen 双向同步已启动（`mutagen.yml`，`rameau` ↔ `Antigravity:/root/Projects/Rameau`），Mac 端未初始化本地 `.git`。
   - 公开 GitHub 仓库已创建并推送：`https://github.com/catclever/Rameau`
   - PVE 初始脚手架提交：`6d3dbec`（`origin/main`），主题色回调勃艮第酒红 `#722F37` 提交：`7b46be7`（`origin/main`）。
   - 备注：PVE 本机 `/root/.config/gh/hosts.yml` 的 GitHub CLI token 已失效，本次建仓通过 Mac `gh` 完成，PVE 推送走 GitHub SSH 密钥（`catclever`）。
