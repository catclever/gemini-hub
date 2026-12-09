---
id: tabletop_arena_host_app_009
title: Build Tabletop Arena Host App & Shoggoth Compatibility Verification
status: completed
priority: high
tags:
- tabletop
- arena
- shoggoth-integration
- stage-3
session: conversation://4e1d2284-a494-49ec-af18-d2cad189ea5b
---

## 背景与依赖关系 (Handoff Context)
- **前置依赖**：必须等待 `tabletop_atoms_library_007`（`libs/tabula-atoms`）与 `tabletop_ws_runtime_and_slot_picker_008`（`libs/tabula-runtime`）均完成并合入后再派发（Stage 3 集成验收）。
- **目标**：新建独立对局运行宿主 **`apps/tabula`（`@agent-k/tabula`）**，串联 `@agent-k/core`（`Renderer` / `LayoutResolver`）、`@agent-k/tabula-protocol`、`@agent-k/tabula-atoms` 与 `@agent-k/tabula-runtime`，内置 2 个脱机 Mock 样板对局，并验证与 `@agent-k/shoggoth` / `tentacles` 编辑态双向兼容。

## 具体需求
1. **搭建 `apps/tabula` 运行时宿主**：
   - 实现静态骨架 `AppSpec` + 动态 `ViewState` → 扁平 `PageSpec` 的投影层（含 `BoardTopologyAtom` 虚拟锚点注入与 `FanHand` 相对坐标计算），接入 `LayoutResolver` 中心点拓扑布局引擎、4 套 `--tabula-*` 主题切换与 WebSocket / Mock 模式切换开关。
   - Vite 开发服务严格绑定 `--host 0.0.0.0`（遵循 `kb/playbook.md` 远程访问规范），并在 `vite.config.ts` 中配置 `resolve.alias` 直指 `libs/tabula-*/src`，防止 HMR 幽灵依赖。
2. **内置 2 个脱机可交互 Mock 样板对局（无需后端即可完整点选试玩）**：
   - **样板 A（无原画纯文字卡牌局）**：验证 CSS Grid 参数化卡面（`GameIcon` 图标 + 费用/效果排版）、暗牌迷雾（`hidden`）、扇形手牌弹性增减、多步指定目标出牌（`useActionSlotPicker`）及 `AuditRejectionMap` 违规悬浮提示。
   - **样板 B（六角格版图 + 锚定棋子局）**：验证 `HexGrid` SVG 渲染、`TokenAtom` 通过 `anchor` 吸附六角格中心跟随移动、以及 `PhaseAndAiHudAtom` 展示模拟 LLM 意图权重与 Jev 动作打分。
3. **编辑态与运行时兼容性验证**：
   - 提供标准 `apps/tabula/spec.json`（及/或 `src/pages/home.json`），编写集成测试验证样板的初始 `AppSpec` JSON 可加载进 `@agent-k/shoggoth`，通过 `tentacles` 拖拽触发 `inverseKinematics` 并由 `handleUpdate` 正确深层同步回 `c.canvas`（同时校验若需持久化 `scale`/`opacity`，`shoggoth/src/App.tsx` 的 `canvas` 透传完整性）。

## 必读知识库与 Graveyard 红线
派发开发前请查阅：
- `kb/playbook.md`（Zellij / `--host 0.0.0.0` 运行规范）
- `kb/knowledge_relative_center_anchor_physics.md`（`shoggoth` 的 `handleUpdate` 状态同步铁律：`c.canvas = { ...c.canvas, ...updates }`）
- `kb/knowledge_monorepo_vite_hmr.md`
- `kb/graveyard/antipattern_untracked_emitted_js.md` & `kb/graveyard/antipattern_react_18_19_jsx_clash.md`

## 验收标准
- `apps/tabula` 类型检查（`npx tsc --noEmit`）、生产构建（`npm run build`）及单测/集成测试全部通过。
- 浏览器启动开发服后，2 个 Mock 样板可完整点选交互并播放事件动画，且无构建告警或 JSX 类型冲突。

## 验证结论

### 1. 质量与功能验证（复用 PVE `dev` 实测证据）
- `npm run typecheck` (`tsc --noEmit`): PASS（0 errors）
- `npm test` (`vitest run`): PASS（2 test files: `shoggothCompat.test.ts` 2/2 含 `AppSpecSchema` 与 `inverseKinematics` + 深层 `c.canvas` 同步验证, `arenaSamples.test.tsx` 2/2 含样板 A/B 全流程交互与 4 主题切换；合计 **4/4 passed, 0 failed**，耗时 1.77s）
- `npm run build` (`tsc --noEmit && vite build`): PASS（715 modules, 2.18s，产出 `dist/index.html`、`dist/assets/index-*.css` 9.30 kB、`dist/assets/index-*.js` 650.24 kB）
- `find src -name "*.js" -o -name "*.jsx"`: PASS（0 文件）

### 2. 交付与环境流向
- Main Repo (`Antigravity:/root/Projects/agent_k`, branch `main`) 选择性提交 `apps/tabula` + `libs` 子模块指针 Commit: `33e2bcc`（17 files, +3627 lines，未干扰 `apps/botanist-studio/` 等其他并行改动）
- PVE 会话 `[agent_k] dev-tabletop_arena_host_app_009` 已回收清理；遵循 `dev-server` 按需启动规范，暂未自动拉起预览服（端口配置为 `0.0.0.0:5179`）。
