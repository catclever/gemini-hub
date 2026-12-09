---
id: kanban_backlog_session_isolation_043
title: Isolate backlog tasks from creation conversation session bindings
status: completed
priority: medium
tags:
- mcp
- kanban
- session
- backlog
- rules
session: conversation://4282f618-0b6a-49c7-a16e-c9884bc4f2c4
---

# Isolate backlog tasks from creation conversation session bindings

## 变更概述
解决头脑风暴/跨项目派发创建 `backlog` 卡片时自动绑定源对话 `session` 导致看板误显示对话关联的问题（规范层 + MCP 数据层双轨隔离）：
1. **清理历史误绑**：通过 `kanban-task-manager` 将 `invoker` 任务 `multi_timescale_synaptic_plasticity_dynamics_015` 的 `session` 显式置为 `null` 并保持 `status: backlog`。
2. **MCP 服务层拦截 (`config/scripts/kanban_mcp_server.py`)**：
   - `create_task`：先校验 `session` 格式（拒绝脏字符串），随后若 `status == 'backlog'` 且传入非空 `session`，强制清空为 `None` 并在返回提示中说明需在推进 `active` 时再绑定。
   - `update_task_status`：显式清空时补充 `(session cleared)` 提示；若 `status == 'backlog'` 时传入非空 `session` 则拒绝绑定并强制清空为 `None`（未传 `session` 时维持 `#042` 兼容，保留已有字段）。
   - 更新两个工具的 docstring，使 MCP schema 直接呈现「backlog 留空、active 绑定」规范。
3. **全局规范同步**：更新 `/Users/kael/.gemini/GEMINI.md`（Section III 新增 **Backlog Session Isolation**）与 `/Users/kael/.gemini/config/plugins/dev-team/skills/project-manager/SKILL.md`（**Session Tracking Lifecycle** 与 **Partially Addressed / Located**）。

## 验证结论
- **质量与功能验证 (Quality & Functional Verification)**:
  - `uv run --offline --with mcp --with pyyaml python3 -m py_compile /Users/kael/.gemini/config/scripts/kanban_mcp_server.py` 语法编译通过（Exit Code 0）。
  - `uv run --offline --with mcp --with pyyaml python3 /Users/kael/.gemini/antigravity/brain/4282f618-0b6a-49c7-a16e-c9884bc4f2c4/scratch/test_kanban_backlog_session.py` 回归单测（`mock agy_meta.get_meta_dir` 临时目录隔离）：`Ran 4 tests in 0.452s — OK`（4 passed, 0 failures, 0 errors），覆盖 `normalize_session_value`、`backlog` 创建自动清空与脏值拦截、`active`/`completed` 正常入盘、`backlog -> active` 绑定、`session="null"` 清空反馈、以及 `status="backlog"` 防误绑与省略保留逻辑。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - 已落盘至 `/Users/kael/Library/XDG_Exile/gemini/config/scripts/kanban_mcp_server.py`、`GEMINI.md` 与 `project-manager/SKILL.md`（工作区 `gemini-hub` 暂未自动 commit/push；已运行的 `kanban-task-manager` MCP 常驻进程需在重启 IDE / 重载 MCP 后生效新代码，磁盘 `#015` 修复已即时生效）。
