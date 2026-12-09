---
id: project_level_permission_restore_066
title: 通过纯注入双擎架构恢复项目级权限控制（支持后台多会话并发隔离）
status: completed
priority: high
tags:
- feature
- injection
- permissions
- rpc
session: conversation://86690a80-ace4-4152-8cb5-e2484f01d735
---

# 通过纯注入双擎架构恢复项目级权限控制（支持后台多会话并发隔离）

## 任务目标与背景
通过 Taichi 纯前端与 Worker 注入恢复被官方 permission-v2 隐藏并锁死的项目级权限控制（Project-Level Permission Control），并确保多项目/多会话后台并行时 100% 物理隔离：
1. 引擎一（原生会话级权限档位并发隔离）：通过 localStorage["jetski.developer.customFlagOverrides"] 与 ConnectRPC SetMendelFlagOverrides 激活 "enable-conversation-scoped-permissions": true，将项目配置的 permissionPreset 通过 UpdateConversationAnnotations 自动同步至该项目下所有根会话（含新建会话，子代理自动递归继承）。
2. 引擎二（ConnectRPC 后台实时流细粒度白名单代批）：监听 trajectorySummaries 实时流中的 waitingSteps，对命中所属项目专属 allow/deny 规则（command / read_file / write_file / read_url / mcp）的待批步骤，直接在后台通过 HandleCascadeUserInteraction 静默完成批准，无需挂载前台 DOM。
3. UI 注入与持久化：结合 worker/project_permissions_api.js（读写 ~/.gemini/config/projects/<projectId>.json）与 web/project_permissions.js，在聊天底部权限选择器及项目设置页提供直观的项目级权限档位与细粒度规则管理面板。
参考知识库：kb/dom-manipulation.md, kb/cdp_direct_debugging.md, kb/settings-modal-viewport-slice.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实现与联调总结
1. **后端 Worker (`worker/project_permissions_api.js`)**：
   - 支持 `list` / `get` / `save` 操作，自动扫描并读写 `~/.gemini/config/projects/<projectId>.json`（完美识别并复用了历史残留的 19 个项目级权限配置）及备份台账 `~/.gemini/antigravity/project_permissions.json`。
2. **前端双擎守护模块 (`web/project_permissions.js`)**：
   - **引擎一（原生同步与会话级并发隔离）**：从 `#root` React Fiber 提取 Redux `store`、`agentService`、`projectManagementService` 与 `featureManagerV2`，将项目级 `permissionPreset` 与 `permissionGrants` 同步至原生 `updateProject` 及项目下所有会话的 `annotations.permissionPreset`。
   - **引擎二（ConnectRPC 后台状态流静默代批守护）**：监听 Redux `trajectorySummaries.summaries` 全局实时流（含后台非激活标签页与递归 8 层以内的 Subagents），严格按 `deny -> ask -> allow -> preset/policy` 优先级判定 `waitingSteps`，命中时直接通过 `handleCascadeUserInteraction` 在后台静默放行并弹出右下角轻提示。
   - **双入口 UI 注入**：
     - 聊天框底部权限选择器左侧注入 `#leviosa-project-perm-badge`（点击展开挂载于 `document.body` 的高透毛玻璃项目权限配置浮层）；
     - Project Settings 页面内原地恢复 `#leviosa-project-settings-perm-wrapper` 项目权限与规则管理卡片。
3. **入口集成 (`web/main.js`, `web/api.js`)**：已合并激活并通过本地 CDP 实机校验。

## 二次迭代（按验收反馈精简职责与迁移顶栏入口）
1. **职责边界解耦**：
   - 保持解锁官方原生 `conversationScopedPermissions`（输入框底部原生选择器专门负责 `This Conversation` 对话级 Preset）；
   - 移除项目权限中的 4 档 Preset 卡片及对会话 Preset 的覆盖，项目级权限严格聚焦于**执行权限（`autoExecutionPolicy`、`sandboxMode`、`command(...)` 规则）**与**文件/网络权限（`fileAccessPolicy`、`internetPolicy`、`read_file` / `write_file` / `read_url` / `mcp` 规则）**。
2. **UI 入口迁移至顶栏项目名左侧**：
   - 彻底移除聊天框底部的 `#leviosa-project-perm-badge`；
   - 在顶栏项目名称正左侧注入极简纯图标盾牌按钮 `#leviosa-topbar-project-perm-btn`（带 `no-drag` 防拖拽吞点击、孔雀顶栏明暗配色自适应 `--topbar-text-color`、启用状态翡翠绿微光指示点与悬浮 Tooltip），点击向下弹出项目文件与执行权限配置浮层。

## 迭代四点验收与优化落地
1. **快速面板精简（会话顶栏下拉）**：
   - 彻底移除执行权限区域，终端执行完全交由聊天底栏的对话级预设（`This Conversation`）接管；
   - 快捷面板高度与结构更加紧凑，仅保留「文件与网络访问策略」以及「项目专属黑白名单（`Allow/Deny` 规则增删列表）」。
2. **设置面板注入锚点重定位**：
   - 注入位置由页面顶部调整为精准挂载在 **Skills 区块正上方**（通过 `findSkillsSectionAnchor()` 动态匹配 `Skills` 标题及 `workspace-customizations-view` 容器）。
3. **设置面板去预设化与纯细粒度控制**：
   - 设置面板内完全剔除任何 Preset 预设卡片，直接提供执行权限策略、沙盒开关、文件网络访问策略及黑白名单规则的纯细粒度配置。
4. **一次性全量激活**：
   - 扫描磁盘 `~/.gemini/config/projects/*.json` 并将所有 19 个已有权限/规则配置的项目全量开启独立项目权限（`taichiProjectPermissionsEnabled = true` 并同步持久化至 `~/.gemini/antigravity/project_permissions.json`）。

## 迭代五：支持已有权限规则原地直接编辑
- 为快捷面板与 Project Settings 卡片中的所有权限规则条目（`.leviosa-perm-grant-chip`）新增**原地直接编辑（In-Place Edit）**交互：
  - 点击规则文本或右侧 `✎` 按钮即可原地切换为行内编辑框（支持修改 `Allow / Deny / Ask` 模式与规则表达式，自动选中括号内参数，`Enter` 保存、`Esc` 取消）；
  - 点击规则左侧的 `ALLOW / DENY` 徽章可一键快速切换放行/拦截状态；
  - 隔离行内输入框的键盘冒泡（`stopPropagation`）与 `user-select: text`，避免宿主全局快捷键抢占输入。

### Inline Rule Edit Bug Fix & Data Recovery (2026-11-11)
- **Data Integrity & Recovery**: Verified zero original rules were lost on `Illmined` (`~/.gemini/config/projects/7c754d14-983d-4941-b6a7-0758a37f4e6f.json` kept all 7 original rules). Merged the 1 newly edited rule `read_file(/Users/kael/Library/XDG_Exile/gemini/Projects/Illmined/)` from bogus `custom-project.json` into `Illmined` (now 8 rules total) and deleted `custom-project.json`.
- **Root Causes Fixed**:
  1. Added `nocache=1`, URL-safe base64 (`b64Url`), and explicit `projectId`/`projectName` query parameters in `web/project_permissions.js` (`saveProjectToWorker`, `loadAllProjectsFromWorker`) and `web/api.js` (`saveProjectPermissions`, `fetchProjectPermissions`), plus hard guard rejecting empty/`custom-project` writes in `worker/project_permissions_api.js`.
  2. Removed `pm.updateProject(rawProj)` from `syncProjectToNativePmService` in `web/project_permissions.js` so `language_server`'s protobuf marshaler never overwrites `~/.gemini/config/projects/<id>.json` or strips `taichiProjectPermissionsEnabled` / wipes grants.
  3. Updated `resolveCurrentUiProject()` in `web/project_permissions.js` to match `activeScreen.startsWith('Project ')` (`"Project General"`).
  4. Preserved original rule category (`origCategory`) when saving bare paths in `commitInlineEdit` and prevented background refreshes from overwriting active `[data-editing="true"]` inputs.
- **Verification**:
  - `node --check` passed (exit 0) on `worker/project_permissions_api.js`, `web/project_permissions.js`, and `web/api.js`.
  - Live CDP multi-rule inline-edit round-trip verified on `antigravity-leviosa` (7 rules -> edit 1 rule -> all 7 preserved after >2.2s across disk, worker, and UI) and `xiaoan-tamagotchi` (5 rules preserved), and hot-reloaded across all open Antigravity windows.

## 验证结论
- **质量验证**：
  - 执行 `node --check web/project_permissions.js`、`node --check worker/project_permissions_api.js`、`node --check web/api.js` 均返回退出码 `0`。
  - 通过本地 CDP (`debug_probe.js`) 在多窗口实机环境中完成 `antigravity-leviosa`（7 条规则）与 `xiaoan-tamagotchi`（5 条规则）的原地编辑持久化回环验证（编辑单条保存并等待 >2.2s 刷新后全量规则条数与内容 100% 完整保留），并确认 `Illmined`（`7c754d14-983d-4941-b6a7-0758a37f4e6f.json`）恢复为完整 8 条规则且清理误生成的 `custom-project.json`。
- **交付留痕**：
  - 已落盘并热重载生效于本地 Taichi 运行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`（`web/project_permissions.js`、`web/api.js`、`web/main.js`、`worker/project_permissions_api.js`），待后续整体同步阶段统一提交至版本库。
