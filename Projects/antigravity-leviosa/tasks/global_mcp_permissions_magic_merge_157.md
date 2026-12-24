---
id: global_mcp_permissions_magic_merge_157
title: 支持全局与项目 MCP 权限按 Server 一键合并为 mcp(server/*)
status: completed
priority: medium
tags:
- permissions
- mcp
- merge
session: conversation://86690a80-ace4-4152-8cb5-e2484f01d735
---

## 需求背景
Antigravity 全局设置页的 **MCP Tools** 区块（以及项目级权限列表）目前积累了大量同一 MCP Server 下的工具级放行规则（如 `mcp(kanban-task-manager/create_task)`、`mcp(kanban-task-manager/list_tasks)`），需要接入现有的 Magic 父路径合并功能，支持按 Server 一键收敛为 `mcp(<server>/*)`。

## 实施方案
1. **前端核心合并引擎 (`web/project_permissions.js`)**:
   - 将 `'mcp'` 加入 `MERGEABLE_EXACT_ACTIONS`。
   - `parseRuleTargetForMergeTree`、`isValidCandidateMergeDir`、`formatMergedDirTargetPath` 适配 `exactAction === 'mcp'`（`kind: 'mcp'`）：归一化 `:` -> `/`，剥离尾部 `/**`/`/*`/`/`，要求 `dirSegs.length >= 1` 且无 `*`/`?` 通配符（严禁跨 server 合并为 `mcp(*)`），合并目标输出为 `${dirSegs.join('/')}/*`。
   - `normalizeBareMergeDirTarget` / `parseRejectedMergeDirEntry` / `formatRejectedMergeDirEntry` 适配 `isMcpHint`，将 `mcp` 屏蔽条目规范化为 `${mode}:mcp:<server>/*`（不误加尾部 `/`）。
   - `renderMergeCandidatesBoxUI` 子路径前缀高亮剥离尾部 `/*` 并兼容冒号分隔的 `server:tool` 展示，确保 `server/` 置灰、工具名加粗高亮。
2. **后端屏蔽目录校验 (`worker/project_permissions_api.js`)**:
   - `normalizeRejectedActionToken` 显式增加 `case 'mcp': return 'mcp';`。
   - `normalizeBareDirTarget` / `normalizeSingleRejectedDir` 适配 `isMcpHint`，将 `mcp` 屏蔽条目规范化为 `${mode}:mcp:<server>/*`，继续仅持久化至 `~/.gemini/antigravity/project_permissions.json`。
3. **验证与防坑**:
   - 保持严格 Fiber 守卫、`disabled` 只读跳过、`data-render-sig` 防抖（规避 `mutation_observer_perpetual_loop_and_style_thrashing.md`）以及不向 `config.json` 写入非标字段。

## 相关知识文档
- `~/.gemini/Projects/antigravity-leviosa/IRON_RULES.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/mutation_observer_perpetual_loop_and_style_thrashing.md`

## 验收交付与实证记录
### 1. 单元测试（`dev` 于合并前单次执行）
执行命令：
`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/project_permissions_api_task_157.js && node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions_task_157.js && node /Users/kael/.gemini/antigravity/brain/86690a80-ace4-4152-8cb5-e2484f01d735/scratch/test_mcp_magic_merge.mjs`
结果：**7 passed, 0 failed**：
- `1`: 真实全局 MCP 规则列表（13 条）精准识别 4 组合并候选并收敛为 5 条，非 MCP 规则保持无损。
- `2`: 防越界底线——跨 Server 单条规则绝不合并为 `mcp(*)`，纯通配符 `mcp(*)` / `mcp(*/*)` 自动忽略。
- `3`: 冗余 `mcp(foo/*)` + `mcp(foo/bar)` 自动收敛为 `mcp(foo/*)`。
- `4`: 冒号分隔 `mcp(foo:bar_a)` + `mcp(foo/bar_b)` 归一化后合并为 `mcp(foo/*)`。
- `5`: `allow:mcp:<server>/*` 与 `deny:mcp:<server>/*` 按模式/类型精准隔离，Worker `save_global_rejected` / `list` 持久化无尾部斜杠且不污染 `config.json`。
- `6`: 嵌套路径 `mcp(srv/ns/tool_a)` + `mcp(srv/ns/tool_b)` 收敛于首层公共祖先 `mcp(srv/ns/*)`，屏蔽后不向上冒泡至 `srv/*`。
- `7`: 原生 `MCP Tools` 区块 Fiber 识别、`disabled` 守卫跳过及预览卡片 `/` 与 `:` 前缀置灰/工具名加粗高亮验证通过。

### 2. 合并后语法校验与运行时 CDP 热重载实测
- **语法检查**：`node --check worker/project_permissions_api.js && node --check web/project_permissions.js` 退出码 `0`。
- **热重载与实时检测**：通过 TaiChi CDP 探针动态重载 `web/project_permissions.js` 并实测 `detectMergeableGrantGroups(permissionGrantsGlobal, [], { filterAction: "mcp" })`，返回：
  `{ reloaded: true, mcpMergeGroupCount: 4, targets: ["mcp(kanban-task-manager/*)", "mcp(knowledge-manager/*)", "mcp(gemini-api_gemini-api-docs/*)", "mcp(env-manager/*)"] }`。
- **当前状态**：运行工作区已合并生效（待公主实操验收后同步推送至 `antigravity-leviosa`）。

### 3. 用户实操验收与 Git 同步备注
- **用户验收**：已确认通过，运行工作区（`/Users/kael/Library/Services/taichi/apps/com.google.antigravity`）生效中。
- **Git 暂缓说明**：检查 `/Users/kael/Projects/antigravity-leviosa` 发现工作区当前有 6 个其他未提交改动文件，且 `web/project_permissions.js` 与 `antigravity-leviosa` 之间尚含 `upgrade_permission_prompt_ui_138`（`in_review`）的未同步改动，因此暂未盲目覆写提交，待公主确认是否一并同步推送。
