---
id: kanban_session_bind_and_validation_042
title: Add optional session binding to update_task_status and UUID validation to create_task
status: completed
priority: high
tags:
- mcp
- kanban
- session
- validation
session: conversation://4a251812-499b-45cb-a456-667111f84a79
---

# Add optional session binding to update_task_status and UUID validation to create_task

## 任务目标与背景
增强 config/scripts/kanban_mcp_server.py 的会话关联能力与校验：
1. 新增共享辅助函数 normalize_session_value(raw)，校验非空值必须为裸 UUID 或 conversation://<uuid>（统一规范化为 conversation://<uuid>），拒绝如项目名 'Finnegan' 等脏值并返回清晰 Error；
2. create_task 在写盘前校验 session 参数并写入规范化值；
3. update_task_status 新增可选参数 session: str = None：传入非空值时校验并写入/更新 meta['session']，未传或为空字符串时保留任务原有 session 不被覆盖。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证 (Quality & Functional Verification)**:
  - `python3 -m py_compile` 语法检查通过（Exit Code 0）。
  - `uv run --with mcp --with pyyaml python3 /Users/kael/.gemini/antigravity/brain/931b6259-8eeb-49cc-972b-b19dc0144443/test_kanban_mcp_server_task_kanban_session_bind_and_validation_042.py` 沙盒单测（mock `agy_meta` 隔离目录）：`Ran 9 tests in 0.297s — OK`（9 passed, 0 failures, 0 errors），覆盖 `normalize_session_value`（裸 UUID / `conversation://<uuid>` 大小写规范化、空值/`null` 识别、拒绝 `"Finnegan"` 等脏值）、`create_task` 前置拦截脏 `session` 与规范化入盘、`update_task_status` 缺省/空白保留原 `session`、补绑新 `session`、显式 `"null"` 清空、`archive/index.md` 同步刷新及归档任务自动复活（并完整回归任务 #041 的全部 5 组用例）。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - 已由 `merger` 备份合入前文件至 `/Users/kael/Library/XDG_Exile/gemini/config/scripts/kanban_mcp_server.bak.py`（705 行）并覆盖写入 `/Users/kael/Library/XDG_Exile/gemini/config/scripts/kanban_mcp_server.py`（767 行），待重启/重载 MCP 进程并由用户验收。
