---
id: scoped_merge_exclusions_and_global_permissions_merge_090
title: 按权限类型隔离合并屏蔽目录并支持全局文件与URL权限自动合并
status: completed
priority: high
tags:
- permissions
- global-settings
- merge
session: 86690a80-ace4-4152-8cb5-e2484f01d735
---

## 需求背景
1. 路径合并屏蔽列表 `rejectedMergeDirs` 之前仅存裸路径（如 `/Users/kael/foo/`），未区分 `mode`（allow/deny/ask）和权限类型（`read_file`/`write_file`/`read_url`/`execute_url`/`download_url`），导致屏蔽某目录的写权限合并时会连带屏蔽同目录的读权限合并。
2. Antigravity 原生 Settings 中的全局权限（`File Reads`、`File Writes` 及 `Network Permissions` 下的 `Read URLs` / `Execute URLs` / `Download files`）缺少同款父路径检测与一键合并功能。

## 实施方案
1. **后端 (`worker/project_permissions_api.js`)**:
   - 支持带作用域前缀 `${mode}:${exactAction}:${normalizedDirPath}` 的屏蔽目录规范化，并向下兼容旧版裸路径条目。
   - 在 `~/.gemini/antigravity/project_permissions.json` (`canonicalStore`) 中独立持久化 `globalRejectedMergeDirs: { local: [], remote: [] }`，新增 `action=save_global_rejected`，绝不向原生 `config.json` 写入非标字段。
2. **前端核心算法与 UI (`web/project_permissions.js`)**:
   - 新增精确动作类型解析与标识映射（`read_file`/`write_file`/`read_url`/`execute_url`/`download_url`），防止 `execute_url`/`download_url` 合并时被折叠为 `read_url`。
   - `parseRuleTargetForMergeTree` 与 `detectMergeableGrantGroups` 支持无协议头域名路径解析、`['allow','deny','ask']` 遍历、`options.filterAction`、以及按 `(mode, exactAction)` 隔离的 `scopedRejectedSet` 屏障。
   - 已拒绝合并目录面板展示权限类型药丸（如 `✓ write` / `✓ read` / `全部类型`）并按 `entry.key` 精准恢复；修复 `positionPopover` 硬编码宽度为 `popoverEl.offsetWidth || 480`。
3. **全局权限原位注入 (`maintainGlobalPermissionMergeControls`)**:
   - 严格通过 `getLatestCommittedFiber` 校验原生 `QR` 组件 `memoizedProps`（排除聊天区/项目浮层/项目设置卡片，防止跨界污染）。
   - 在 `div.shrink-0` 尾部注入 `.leviosa-global-perm-tools` 并通过 CSS `flex-direction: row-reverse` 视觉置于原生 `Add` 按钮左侧（保持 VDOM `childNodes[0]` 不变），预览框挂载到静态 `KQ` 标题栏换行处，通过克隆保留原型/$typeName 并调用原生 `onChangeGrants` 实时刷新保存。

## 相关知识文档
- `~/.gemini/Projects/antigravity-leviosa/IRON_RULES.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/kb-trigger-silent-crash-and-clipping.md`

## 验收交付与实证记录
### 1. 单元测试（`dev` 于合并前单次执行）
执行命令：
`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/project_permissions_api_task_090.js && node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions_task_090.js && node /Users/kael/.gemini/antigravity/brain/86690a80-ace4-4152-8cb5-e2484f01d735/scratch/test_scoped_and_global_merge.mjs`
结果：**9 passed, 0 failed (total 9)**：
- `1a/1b/1c`: 按 `mode:exactAction:dir` 精准隔离屏蔽屏障（同一目录屏蔽 `write_file` 不影响 `read_file`；保留向上冒泡天花板拦截、不影响更深子目录；隔离 `allow` 与 `deny` 并覆盖 `ask` 模式）。
- `2`: 旧版裸路径屏蔽项兼容并解析为 `isLegacyWildcard=true`。
- `3a/3b`: URL 合并精准保留 `read_url` / `execute_url` / `download_url` 原始动作类型与徽标，支持无协议头域名合并并避免跨域名/跨类型误合并。
- `4`: 34 条混合全局权限下 `filterAction` 与 `applySelectedMergeGroupsToGrants` 无损合并。
- `5`: Worker `save_global_rejected` / `save` / `list` 原子读写 `project_permissions.json` 且不污染 `config.json`。
- `6`: React 18 HostRoot 双缓冲 Fiber 解析、跨区作用域守卫、`disabled` 只读区域跳过/清理、`$typeName` 原型克隆及原生 `QR` 区块 DOM 无冲突注入。

### 2. 合并后语法校验与运行时 CDP 热重载验证
- **语法检查**：`node --check worker/project_permissions_api.js && node --check web/project_permissions.js` 退出码 `0`。
- **热重载与 Worker 实测**：通过 TaiChi CDP 探针动态重载 `web/project_permissions.js` 并调用 `http://127.0.0.1:9216/api/script/apps/com.google.antigravity/worker/project_permissions_api?action=list&nocache=1`，实测返回 `{ reloadRes: "reloaded", apiSuccess: true, hasGlobalRejectedMergeDirs: true, globalRejectedMergeDirs: { local: [], remote: [] } }`。
- **交付状态**：运行工作区（`/Users/kael/Library/Services/taichi/apps/com.google.antigravity`）已合并生效，等待公主实操验收后同步至版本库（`/Users/kael/Projects/antigravity-leviosa`）。

### 3. 版本库同步与发布追溯
- **双工作区同步**：已同步 `web/project_permissions.js` 与 `worker/project_permissions_api.js` 至 `/Users/kael/Projects/antigravity-leviosa`，并在目标仓库执行 `node --check` 语法校验通过（退出码 `0`）。
- **Git 提交与推送**：Commit `711759e`（`feat(permissions): scope merge exclusions by action/mode and add global file/URL merge (#090)`，`2 files changed, 1266 insertions(+), 331 deletions(-)`）已推送至 `origin/main`（`72c05b5..711759e`）。
- **用户实操验收**：用户已确认通过。
