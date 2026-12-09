---
id: kanban_archive_and_numeric_sort_041
title: Add archive_tasks tool, archive-aware numbering, and numeric sort to kanban_mcp_server.py
status: completed
priority: high
tags:
- mcp
- kanban
- archive
- numbering
session: conversation://4a251812-499b-45cb-a456-667111f84a79
---

# Add archive_tasks tool, archive-aware numbering, and numeric sort to kanban_mcp_server.py

## 任务目标与背景
改造 config/scripts/kanban_mcp_server.py：
1. get_next_task_number 联合扫描 tasks/*.md 与 tasks/archive/**/*.md 取最大编号 + 1，保证归档后全局单调递增不重号；
2. 修复 find_task_file 中同 slug 多匹配的排序逻辑，从字符串排序改为按解析出的整数编号排序（解决 999 vs 1000 倒挂）；
3. find_task_file 支持先查热层再兜底查 tasks/archive/**/*.md，且 update_task_status 将已归档任务切回非 completed 状态时自动移回热层目录；
4. 新增 archive_tasks 工具（支持 keep_recent / dry_run，仅归档 completed 任务，并生成/更新 tasks/archive/index.md）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证 (Quality & Functional Verification)**:
  - `python3 -m py_compile` 语法检查通过（Exit Code 0）。
  - `uv run --with mcp --with pyyaml python3 /Users/kael/.gemini/antigravity/brain/0c3afe49-5227-487a-917d-eb4a2742822d/test_kanban_mcp_server_task_kanban_archive_and_numeric_sort_041.py` 沙盒单测（mock `agy_meta` 隔离目录）：`Ran 5 tests in 0.302s — OK`（5 passed, 0 failures, 0 errors），完整覆盖 `_extract_task_number`、`999 -> 1000 -> 1001` 跨归档递增、同 slug 数字排序修复、热层优先/冷层兜底查找、`update_task_status` 自动复活与 `restored{N}_` 命名防覆盖、`archive_tasks` (`dry_run` / `keep_recent` / `archive/index.md` 转义生成) 及畸形 YAML 容错。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - 已由 `merger` 备份原文件至 `/Users/kael/Library/XDG_Exile/gemini/config/scripts/kanban_mcp_server.bak.py`（466 行）并合入目标文件 `/Users/kael/Library/XDG_Exile/gemini/config/scripts/kanban_mcp_server.py`（705 行），待重启/重载 MCP 进程并由用户验收。
