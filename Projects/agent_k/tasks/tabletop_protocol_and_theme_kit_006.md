---
id: tabletop_protocol_and_theme_kit_006
title: Create Tabletop Protocol Schemas & Zero-Art Theme Kit
status: completed
priority: high
tags:
- tabletop
- protocol
- theme-kit
- stage-1
session: conversation://4e1d2284-a494-49ec-af18-d2cad189ea5b
---

## 背景与定位 (Handoff Context)
为外部 Ruby `Amber` 通用桌游规则引擎与分层 AI（LLM 战略意图 + Jev 战术动作）构建 `agent_k` 端「**Tabula** 通用桌游声明式展示层（Universal Tabletop Presentation Layer）」的前置协议与视觉底座（Stage 1，无前置阻塞）。
本任务不硬编码任何具体桌游规则，而是复用 `@agent-k/core` 的 `AppSpec` 与 `CanvasPropsSchema`（`{ cx, cy, anchor, width, height, rotation, zIndex, scale, opacity }`）。

> **命名家族已锁定（2026-12-07）**：统一采用 **`tabula`** 前缀：
> - `libs/tabula-protocol`（`@agent-k/tabula-protocol`）— 本任务
> - `libs/tabula-atoms`（`@agent-k/tabula-atoms`）— `007`
> - `libs/tabula-runtime`（`@agent-k/tabula-runtime`）— `008`
> - `apps/tabula`（`@agent-k/tabula`）— `009`

## 具体需求
1. **建立共享子包 `libs/tabula-protocol`（`@agent-k/tabula-protocol`，纳入根 `npm workspaces`）**：
   - **Zod 运行时 Schema + `z.infer` 导出 TypeScript 协议类型**（由我们主导 v1 干净标准协议，兼顾编译期类型与 `008` WebSocket 帧运行时校验）：
     - `ViewStateSchema` / `ViewState`：经后端 `ViewProjector` 迷雾裁剪（Fog of War）后的单玩家视角盘面快照（对手暗牌仅传数量与 `hidden: true` / `:hidden` 标记，绝不泄露暗牌面信息）。
     - `DomainEventSchema` / `DomainEvent` 联合类型：涵盖 `card_drawn`、`card_played`、`entity_moved`、`card_tapped`、`resource_changed`、`dice_rolled`、`phase_changed`、`ai_intent_updated`。
     - `LegalActionSlotTreeSchema` / `LegalActionSlotTree`（多步动作槽位树）：`{ actionId, label, steps: [{ slotName, prompt, candidates: string[] }] }` 与回传 `PlayerActionPayloadSchema` / `PlayerActionPayload`。
     - `AuditRejectionMapSchema` / `AuditRejectionMap`：记录后端 `Amber::Failure` 拦截原因（按实体/动作 ID 映射拒绝文案，供前端置灰与悬浮提示）。
2. **零美术成本的开源视觉套件**：
   - `GameIcon` 组件：支持按语义图标名渲染 `Game-Icons.net` 风格的纯内联 `<svg>` 图标，并支持通过 CSS 变量/props 动态注入填充色、描边与发光滤镜。
   - 内置 `Kenney` CC0 风格基础桌游几何配件 SVG/底纹兜底（米宝小人 Meeple、多面骰面、基础卡背花纹、桌面底纹）。
   - 预置 4 套 **原生 CSS Variables（`--tabula-*`）** 桌游主题皮肤（`euro-retro` 德式羊皮纸、`dark-fantasy` 暗金奇幻、`sci-fi` 赛博科幻、`classic-felt` 经典绿绒牌桌，避免 Tailwind v3/v4 跨包样式冲突），并提供从封面图 URL 提取主色调的轻量辅助函数。

## 必读知识库与 Graveyard 红线
派发开发前请查阅：
- `kb/knowledge.md`
- `kb/knowledge_monorepo_vite_hmr.md`（**红线**：`package.json` 的 `main`/`module`/`exports` 必须与 `vite.config.ts` 的 `build.lib.fileName` 严格一致）
- `kb/graveyard/antipattern_untracked_emitted_js.md`（**红线**：`tsconfig.json` 必须开启 `"noEmit": true`，严禁在 `src/` 下输出 `.js` 污染 Rollup 构建）
- `kb/graveyard/antipattern_react_18_19_jsx_clash.md`（**红线**：统一 `@types/react` 为 `^19.2.x`，跨包边界必要时使用 `React.ComponentType<any>`）

## 验收标准
- Zod Schema 与 TypeScript 类型导出完整，协议帧校验、主题切换与图标渲染具备 Vitest 单元测试。
- 子包 `npm run build` 与 `npx tsc --noEmit` 全部通过，且 `src/` 目录下无生成 `.js` 产物。

## 验证结论

### 1. 质量与功能验证（复用 PVE `dev` 实测证据）
- `npm run typecheck` (`tsc --noEmit`): PASS（0 errors）
- `npm test` (`vitest run`): PASS（2 test files: `protocol.test.ts` 6/6, `visualKit.test.ts` 7/7；合计 **13/13 passed, 0 failed**）
- `npm run build` (`tsc --noEmit && vite build`): PASS（产出 `dist/tabula-protocol.js` 40.40 kB、`dist/tabula-protocol.umd.cjs` 30.83 kB、`dist/index.d.ts` 及子模块 `.d.ts`，与 `package.json` `exports` 严格一致）
- `find src -name "*.js" -o -name "*.jsx"`: PASS（0 文件，`src/` 无 `.js` 污染）

### 2. 交付与环境流向
- Submodule `libs` (`Antigravity:/root/Projects/agent_k/libs`, branch `main`) Commit: `5240ee8`（17 files, +2705 lines，已通过 Mutagen 同步回本地 Mac；未动及主仓 `apps/botanist-studio/` 及其他并行改动）
- PVE 会话 `[agent_k] dev-tabletop_protocol_and_theme_kit_006` 已回收清理。
