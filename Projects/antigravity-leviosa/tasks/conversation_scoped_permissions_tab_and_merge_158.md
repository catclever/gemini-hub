---
id: conversation_scoped_permissions_tab_and_merge_158
title: 新增当前会话权限托管 Tab、原生历史审批合并与一键提升到项目权限
status: in_review
priority: high
tags:
- permissions
- conversation
- merge
session: conversation://86690a80-ace4-4152-8cb5-e2484f01d735
---

## 需求背景
Antigravity 仅在历史轨迹 `steps[i].permissions.permissionGrants[]`（`scope: 1=ONCE`, `scope: 2=CONVERSATION`）中记录会话级授权，没有独立的本地配置文件或修改/删除 RPC。需要提供会话级权限管理面板与父目录 Magic 合并能力，并支持一键提升到项目权限。

## 架构方案（零改库 · Leviosa 会话覆盖层）
1. **后端持久化 (`worker/project_permissions_api.js`)**:
   - 新增独立文件 `~/.gemini/antigravity/conversation_permissions.json`（支持 `LEVIOSA_TEST_CONVERSATION_STORE_PATH` 测试覆盖），绝不修改原生 `conversations/*.db` 或 `config.json`。
   - 数据结构：`{ version: 1, updatedAt, conversations: { [cascadeId]: { allow, deny, ask, rejectedMergeDirs, updatedAt } } }`。
   - 新增 action：`list_conversations` / `get_conversation` / `save_conversation` / `delete_conversation`（复用原子写盘与 scoped `rejectedMergeDirs` 规范化，不在模块顶层缓存跨请求可变会话状态）。
2. **前端第 3 个 Tab「当前会话」 (`web/project_permissions.js`)**:
   - 在现有 `#leviosa-project-perm-popover` 顶栏弹窗中新增第 3 个 Tab `当前会话`（与 `权限规则` / `MCP 隔离` 并列，不增加顶栏按钮）。
   - **会话托管规则区**：增/删/改、切换 allow/deny/ask、一键清空、`🪄` 父目录合并（支持 `read_file`/`write_file`/`read_url`/`mcp`）、`🚫` 按类型屏蔽。
   - **原生审批历史发现区**：只读调用 `agentService.getCascadeTrajectory({ cascadeId })`（仅在打开 Tab 或点击刷新 / `stepCount` 变化时按需拉取），默认同时扫描 `scope === 2`（本会话）与 `scope === 1`（仅本次）的已批记录；直接复用 `detectMergeableGrantGroups` 自动标出可合并父目录候选，提供「合并到当前会话」和「一键提升到项目权限」两个操作。
3. **守护进程优先级执行 (`scanAndAutoApproveWaitingSteps` / `evaluatePermissionStep`)**:
   - 子代理自动继承其 `rootConversationId` 的会话规则。
   - 优先级安全顺序：**项目 explicit `deny` > 会话 `deny` > 会话 `ask` > 会话 `allow` > 项目 `ask` > 项目 `allow` > 项目策略**（即便项目未开启独立覆盖，会话托管规则仍可生效！）。
   - 命中会话规则放行时弹出顶部 Toast（`💬 当前会话` + 动作药丸 + 目标路径）。

## 相关知识文档
- `~/.gemini/Projects/antigravity-leviosa/IRON_RULES.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/mutation_observer_perpetual_loop_and_style_thrashing.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/taichi_worker_nocache_chunk_session_loss.md`

## 验收交付与实证记录
### 1. 单元测试（`dev` 于合并前单次执行）
执行命令：
`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/project_permissions_api_task_158.js && node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions_task_158.js && node /Users/kael/.gemini/antigravity/brain/86690a80-ace4-4152-8cb5-e2484f01d735/scratch/test_conversation_permissions.mjs`
结果：**9 passed, 0 failed**（`node --check` 均通过）：
- `1a–1e`: Worker `save_conversation` / `get_conversation` / `list_conversations` / `list` / `delete_conversation` CRUD、无效 `cascadeId` 校验、scoped `rejectedMergeDirs`、空记录自动裁剪，且不触碰 `config.json` 与 `conversations/*.db`。
- `2`: `resolveRootConversationId` 支持根会话、3 层嵌套子代理、`battleMode`、`fork` 与循环防死锁。
- `3`: `extractNativeConversationGrantsFromTrajectory` + `detectMergeableGrantGroups` 精准识别 `scope=1/2`、去重并保持 `deny > ask > allow`、忽略其他作用域、支持 `mcp` 冒号转斜杠及合并候选识别。
- `4`: `evaluateEffectivePermissionStep` 精确执行安全优先级（项目 `deny` > 会话 `deny` > 会话 `ask` > 会话 `allow` > 项目兜底），且在 `projConfig` 为空或未启用时仍生效。
- `5`: `renderPermissionConfigControls` 仅在顶栏浮层（`!isEmbeddedCard`）渲染 `💬 当前会话` Tab，不污染项目设置卡片。

### 2. 合并后语法校验与运行时 CDP 热重载实测
- **语法检查**：`node --check worker/project_permissions_api.js && node --check web/project_permissions.js` 退出码 `0`。
- **热重载与端到端实测**：通过 TaiChi CDP 探针动态重载 `web/project_permissions.js` 并实测当前对话 `86690a80-ace4-4152-8cb5-e2484f01d735` 与 Worker 接口，返回：
  - `webRes`: `{ reloaded: true, nativeStats: { cid: "86690a80-ace4-4152-8cb5-e2484f01d735", sessionCount: 0, onceCount: 51, mergeCandidates: ["read_file(/Users/kael/Library/XDG_Exile/gemini/Projects/antigravity-leviosa/)"] } }`
  - Worker `action=list_conversations`: `{ workerSuccess: true, workerAction: "list_conversations", hasConversationsObj: true }`
- **当前状态**：运行工作区已合并生效，待公主在顶栏盾牌弹窗体验验收（`dev` 挂起待验，Git 暂缓与 `#138`/`#157` 统一确认同步）。

### 3. 返工修复：过滤已覆盖原生候选与覆盖徽标（实测通过）
- **根因**：点击「合并到会话」后规则已写入 `conversation_permissions.json`，但下方原生审批历史区未按精确权限类型剔除已被「会话托管规则」或「已启用项目权限」覆盖的子规则，导致合并后同一候选卡片仍滞留展示；明细列表仅做精确字符串比对。
- **修复**：在 [project_permissions.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js) 中新增并导出 `isExactActionRuleCovered`、`getPendingNativeMergeCandidates`（渲染与事件绑定共用单源），明细区展示 `已托管` / `会话已覆盖` / `项目已覆盖` 徽标与 `已覆盖 N 条` 统计，并修复 `promoteRuleToProject` 后强制原地刷新 `conversation` Tab。
- **验证**：`node --check` 退出码 `0`；`dev` 单测 `test_conversation_permissions.mjs` **12 passed, 0 failed**；CDP 热重载并在当前对话 `86690a80-ace4-4152-8cb5-e2484f01d735` 实测：`rawNativeCandidates: 1` → `pendingAfterFilter: 0`。
