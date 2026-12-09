---
id: unify_subagent_count_and_cleanup_pipeline_108
title: 统一对话历史 Subagent 单源真相统计、修复清理顺序倒挂并补齐 CLI 分库与孤儿附属回收
status: completed
priority: high
tags:
- history
- subagents
- cleanup
- sqlite
- bugfix
session: conversation://4853eade-bf7f-4507-96ff-33afc1c6986d
---

## 目标
根治对话历史面板中“不清理时 subagent 数量偏多，清理后偏少甚至归零”的双侧口径漂移问题，并补齐 `antigravity-cli` 分库子代理与孤儿 `annotations/`/`presence/` 回收。

## 核心改造
1. **倒转并统一 `clean_subagents` 链路**（`worker/conversation_history_api.js` + `scripts/clean_subagents.py`）：
   - 移除 `clean_subagents` 中抢跑裸删 SQLite 的步骤 1，改为先运行 `clean_subagents.py --min-age-hours <h>`，让其读取实时 `conversation_summaries.db` 的运行态/索引态，基于 `immutable=1` Protobuf 元数据安全删盘并仅删除真正清理成功的 UUID 对应的 SQLite 行。
   - `clean_subagents.py` 扩展支持：(a) 清理纯幽灵 SQLite 子代理行（磁盘 `.db`/`.pb`/`brain/` 均已消失、非运行态且超龄）；(b) 同步扫描并清理 `~/.gemini/antigravity-cli/` 分库的过期子代理（同样执行 `immutable=1` Protobuf 主会话保护，绝不误伤 CLI 主对话）；(c) 安全回收对应 `.db` 已不存在且超过 `min_age_hours` 的孤儿 `annotations/*.pbtxt` 与 `presence/*`；(d) 支持 `--json` 输出结构化摘要供后端透传。
2. **单源真相子代理统计**（`worker/conversation_history_api.js`）：
   - `action=list` 的 `subagentSql` 改为查询明细行并校验本地磁盘实体（`localConvSet` 或 `brain/<uuid>` 存在，或 `RUNNING` 运行态），仅统计真子代理（`nesting_depth > 0` 或 `parent_conversation_id != ''`），过滤掉幽灵行且不再将 CLI 主会话误算为子代理。
   - 同步扫描 `~/.gemini/antigravity-cli/` 的真实子代理（同样校验本地 `.db`/`brain` 存在性），以及主目录中“磁盘有 `.db` 但未入 SQLite 索引”的极少数脱库子代理（带内存缓存 + `immutable=1` Protobuf 识别，按 `root_id`/`parent_id` 归属回对应项目）。
   - 搜索/过滤态下 `totalSubagents` 严格等于当前展示 `groups` 的 `subagentCount` 之和；全量态下区分可见分组与无主会话孤立子代理，确保顶栏与项目卡片完全对齐。
3. **前端状态透传与提示优化**（`web/history_view.js`）：
   - 顶栏/项目徽标 Tooltip 展示真实口径说明（含运行中/受保护数量与 CLI 子代理信息）；点击 `Clean Subagents` 后在反馈提示中简明展示本次实际清理与受保护跳过数量。

## 参考知识库
- `/Users/kael/Library/XDG_Exile/gemini/Projects/antigravity-leviosa/kb/antigravity_db_storage_and_pruning_spec.md`
- `/Users/kael/Library/XDG_Exile/gemini/Projects/antigravity-leviosa/IRON_RULES.md`

## 验证结论
1. **质量验证（单次单测复用 + 实时只读巡检）**：
   - `dev` 子代理单次隔离端到端测试：`node /Users/kael/.gemini/antigravity/brain/234588f4-0156-41fa-b95b-07fb16a10dd2/test_task_108.js` 退出码 `0`，**6/6 通过、0 失败**（覆盖语法检查、清理前过滤幽灵行与 CLI 主会话、脱库 `.db` 识别且不触碰 `.db-shm` mtime、搜索/过滤总数守恒、`--dry-run --json`、清理后保留 1h 内活跃与运行中子代理且清理过期 IDE/CLI 子代理与孤儿附属文件）。
   - 合并后实时只读巡检（`verify_live_108.py`）：
     - `action=list&nocache=1` 返回 `totalSubagents: 42, visibleSubagents: 42, unattachedSubagents: 0, runningSubagents: 1, cliSubagents: 35, ghostSubagents: 0`（7 个 IDE 活跃/近期子代理 + 35 个 CLI 历史子代理，顶栏与项目分组 100% 守恒）。
     - `action=list&nocache=1&search=Cartridge` 返回 `totalSubagents: 5 === sum(group.subagentCount)`（`CONSERVED: True`）。
     - `clean_subagents.py --dry-run --json` 精确识别 IDE `protectedRunning=1, protectedRecent=6, protectedMain=4, orphanAux=282` 与 CLI `deletedTargets=68 (35 .db + 33 brain), orphanAux=5, protectedMain=38, freedBytes≈250.2MB`。
2. **交付记录**：
   - 已通过 `merger` 合入运行时目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity`（`scripts/clean_subagents.py`、`worker/conversation_history_api.js`、`web/history_view.js`，原文件已保留 `.bak` 备份）。
   - 已双向同步至开发仓库 `/Users/kael/Projects/antigravity-leviosa` 并经 `cmp -s` 字节级校验完全一致（`SYNC_OK`）。待用户页面验收后结项。

- **人工页面验收通过**：用户在历史大厅实际点击 `Clean Subagents` 后，35 个过期 CLI 子代理与 287 个孤儿附属文件成功清理，页面精准回落并保留最近 1 小时活跃/运行中的 `7` 个子代理（与 `dry-run` 预测 100% 吻合）。
