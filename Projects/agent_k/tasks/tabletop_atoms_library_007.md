---
id: tabletop_atoms_library_007
title: Build Declarative Tabletop Atoms Library (libs/tabletop-atoms)
status: completed
priority: high
tags:
- tabletop
- atoms
- stage-2
session: conversation://4e1d2284-a494-49ec-af18-d2cad189ea5b
---

## 背景与依赖关系 (Handoff Context)
- **前置依赖**：必须等待 `tabletop_protocol_and_theme_kit_006`（`libs/tabula-protocol`）完成并合入后再派发。
- **并行关系**：与 `tabletop_ws_runtime_and_slot_picker_008`（`libs/tabula-runtime`）互不阻塞，可在 Stage 2 并行开发。
- **目标**：在 **`libs/tabula-atoms`（`@agent-k/tabula-atoms`）** 中基于 `@agent-k/core` 的 `CanvasPropsSchema`（`{ cx, cy, anchor, width, height, rotation, zIndex, scale, opacity }`）与 `@agent-k/tabula-protocol` 实现 6 大通用桌游声明式原子组件。

## 具体需求
1. **`CardAtom`（双模自适应卡牌）**：
   - 有插画 URL 时渲染卡图；**无插画（BGG 纯文字卡表）时**，使用 CSS Grid 参数化排版「标题栏 + 费用/数值角标 + 中央 `GameIcon` 彩色矢量主图 + 自适应字号的效果富文本 + 关键词悬浮气泡」。
   - 原生支持 `hidden` 牌背态、横置态（`rotation: 90`）、合法候选高亮态、以及违规置灰态（Hover 展示 `AuditRejectionMap` 拦截文案）。
2. **`ZoneAtom`（含动态子项弹性排布器）**：
   - 支持 `FanHand`（手牌扇形容器：提供纯函数 `computeFanHandLayout` 按当前子卡数量动态计算相对容器中心的 `{ cx, cy, rotation }`，子卡保持顶层扁平并通过 `anchor: handZoneId` 挂载，Hover 抬起置顶用局部样式实现不污染 `AppSpec.canvas`）、`StackPile`（牌库/弃牌堆厚度感与剩余张数角标）、`RowMarket`（公共牌列）与 `PlayerTableau`（个人面板区）。
3. **`BoardTopologyAtom`（声明式 SVG 万用版图）**：
   - 基于矢量 `<svg>` 统一支持 `HexGrid`（六角格）、`SquareGrid`（方格网）、`NodeGraph`（点线连接图）。
   - 提供纯函数 `projectTopologyAnchors(boardComp)` 将每个格子/节点投影为锚定到 `boardComp.id` 的轻量虚拟锚点（`{ id: cellId, canvas: { anchor: boardId, cx: dx, cy: dy, width, height } }`），使 `TokenAtom` 通过 `LayoutResolver` 两跳递归（`token -> cell -> board`）吸附格子中心并随棋盘整体移动。
4. **`TokenAtom` & `ResourceCounterAtom`**：支持通过 `anchor` 挂载在地块或卡牌上跟随移动的米宝棋子、金币/血量/分数徽章。
5. **`DiceAtom`**：支持多面骰点数状态展示与投掷翻转过渡态。
6. **`PhaseAndAiHudAtom`**：顶部阶段流转横幅 + 可折叠 **AI 思考透视面板**（展示后端推送的 LLM 战略意图权重条 `Intent Vector` 与 Jev 战术动作评分分布）。

## 必读知识库与源码实操约束
派发开发前请查阅：
- `kb/knowledge_relative_center_anchor_physics.md`（严遵中心点相对坐标与 `LayoutResolver` 拓扑挂载规范）
- `kb/knowledge_monorepo_vite_hmr.md`（校验 `package.json` `exports` 与 `vite.config.ts` `build.lib.fileName` 强一致）
- `kb/graveyard/antipattern_untracked_emitted_js.md`（`tsconfig.json` 必须开启 `"noEmit": true`）
- `kb/graveyard/antipattern_react_18_19_jsx_clash.md`（统一 `@types/react` 为 `^19.2.x`，跨包边界必要时使用 `React.ComponentType<any>`）
- **核心渲染器铁律**：
  1. `@agent-k/core` 的 `CanvasContainer` 外层默认设置 `pointerEvents: 'none'`，因此所有可交互原子根元素**必须显式设置 `pointer-events: auto`**。
  2. `LayoutResolver` 将宽高强转 `Number(rawWidth) || 0`，所有原子默认与导出尺寸**必须使用纯数字像素宽高**。
  3. 视觉样式优先消费 `--tabula-*` CSS Variables，避免跨包 Tailwind v3/v4 冲突。

## 验收标准
- 6 大原子组件及 `computeFanHandLayout` / `projectTopologyAnchors` 单元测试与渲染验证通过（含扇形手牌边界、暗牌遮罩、两跳中心点锚定）。
- `npm run build` 与 `npx tsc --noEmit` 通过，且 `src/` 无 `.js` 污染。

## 验证结论

### 1. 质量与功能验证（复用 PVE `dev` 实测证据）
- `npm run typecheck` (`tsc --noEmit`): PASS（0 errors）
- `npm test` (`vitest run`): PASS（2 test files: `layout.test.ts` 5/5 含 `@agent-k/core` `LayoutResolver` 两跳锚点集成, `atoms.test.tsx` 13/13；合计 **18/18 passed, 0 failed**）
- `npm run build` (`tsc --noEmit && vite build`): PASS（产出 `dist/tabula-atoms.js` 80.13 kB、`dist/tabula-atoms.umd.cjs` 40.34 kB、`dist/index.d.ts`，与 `package.json` `exports` 严格一致）
- `find src -name "*.js" -o -name "*.jsx"`: PASS（0 文件）

### 2. 交付与环境流向
- Submodule `libs` (`Antigravity:/root/Projects/agent_k/libs`, branch `main`) Commit: `e6967d0`（20 files, +3864 lines，已同步回本地 Mac）
- PVE 会话 `[agent_k] dev-tabletop_atoms_library_007` 已回收清理。
