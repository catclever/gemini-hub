---
id: tabletop_ws_runtime_and_slot_picker_008
title: Build Tabletop WebSocket Runtime & Action Slot Picker
status: completed
priority: high
tags:
- tabletop
- runtime
- websocket
- stage-2
session: conversation://4e1d2284-a494-49ec-af18-d2cad189ea5b
---

## 背景与依赖关系 (Handoff Context)
- **前置依赖**：必须等待 `tabletop_protocol_and_theme_kit_006`（`libs/tabula-protocol`）完成并合入后再派发。
- **并行关系**：与 `tabletop_atoms_library_007`（`libs/tabula-atoms`）互不阻塞，可在 Stage 2 并行开发。
- **目标**：在 **`libs/tabula-runtime`（`@agent-k/tabula-runtime`）** 中实现前端对局运行时核心——多步动作槽位点选器、时序动画队列播放器与双模通信传输层（支持纯前端脱机 Mock 回放，不阻塞等待 Ruby `Amber` 后端）。

## 具体需求
1. **通用多步点选状态机 (`useActionSlotPicker`)**：
   - 消费 `@agent-k/tabula-protocol` 的 `LegalActionSlotTree`：自动高亮当前步骤 `candidates` 包含的组件 ID。
   - 玩家点击后锁入当前槽位并自动推进至下一步候选集合；支持取消/回退上一步；全部槽位填满后回调 `onCommitAction(PlayerActionPayload)`。
2. **时序动画队列播放器 (`EventAnimationQueue`)**：
   - 接收每次结算的 `{ viewState, events }` 载荷：按序串行播放 `events` 对应的位移（`cx/cy/rotation` 平滑过渡）、翻牌与数值飘字动画。
   - 仅在对局播放期启用过渡态类（编辑态关闭以防 `Tentacles` 拖拽拖尾）；动画队列清空后强制与 `viewState` 快照对齐，确保断线重连与后端 Undo 悔棋的绝对状态一致性。
3. **双模通信层 (`TabletopTransport` / `TabulaTransport`)**：
   - `WebSocketTransport`：连接外部 Ruby `Amber` 服务，内置心跳、自动重连，并直接复用 `@agent-k/tabula-protocol` 的 Zod Schema 做入站协议帧校验。
   - `MockReplayTransport`：支持喂入静态对局脚本与模拟玩家出牌响应，供 `apps/tabula` 无后端独立开发和回归测试使用。

## 必读知识库与 Graveyard 红线
派发开发前请查阅：
- `kb/knowledge.md`
- `kb/knowledge_monorepo_vite_hmr.md`（校验 `package.json` `exports` 与 `vite.config.ts` `build.lib.fileName` 强一致）
- `kb/graveyard/antipattern_untracked_emitted_js.md`（`tsconfig.json` 必须开启 `"noEmit": true`）
- `kb/graveyard/antipattern_react_18_19_jsx_clash.md`（统一 `@types/react` 为 `^19.2.x`）

## 验收标准
- `useActionSlotPicker` 多步选择/回退、`EventAnimationQueue` 串行播放与快照对齐、`MockReplayTransport` 与 `WebSocketTransport` Zod 帧校验均具备完整单元测试。
- `npm run build` 与 `npx tsc --noEmit` 通过，且 `src/` 无 `.js` 污染。

## 验证结论

### 1. 质量与功能验证（复用 PVE `dev` 实测证据）
- `npm run typecheck` (`tsc --noEmit`): PASS（0 errors）
- `npm test` (`vitest run`): PASS（4 test files: `actionSlotPicker.test.tsx` 4/4, `eventAnimationQueue.test.tsx` 3/3, `webSocketTransport.test.ts` 2/2, `mockReplayAndMatch.test.tsx` 2/2；合计 **11/11 passed, 0 failed**）
- `npm run build` (`tsc --noEmit && vite build`): PASS（产出 `dist/tabula-runtime.js` 32.57 kB、`dist/tabula-runtime.umd.cjs` 24.36 kB、`dist/index.d.ts`，与 `package.json` `exports` 严格一致）
- `find src -name "*.js" -o -name "*.jsx"`: PASS（0 文件）

### 2. 交付与环境流向
- Submodule `libs` (`Antigravity:/root/Projects/agent_k/libs`, branch `main`) Commit: `14bc661`（17 files, +3208 lines，已同步回本地 Mac）
- PVE 会话 `[agent_k] dev-tabletop_ws_runtime_and_slot_picker_008` 已回收清理。
