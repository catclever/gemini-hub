---
id: turntable_viewport_size_selector_014
title: Add 36F turntable viewport size selector (default 260px)
status: completed
priority: medium
tags:
- botanist-studio
- turntable
- ux
session: conversation://c468a85d-fdba-4b6b-bb4c-bc78726e5a57
---

# Add 36F turntable viewport size selector (default 260px)

## 变更概述
为 TurntableViewportBlock 增加 36F 转盘视口尺寸档位切换（140px 游戏原尺寸 / 260px 经典锐利 / 440px 质检大图 / 自适应），并将默认显示尺寸由 440px 调整为 260px 以对齐原版 psy_garden 锐度。同时更新 presets.ts 中 tt-viewport 子块标题为「36F 转盘视口」。

## 验证结论
1. **质量验证**：
   - 在 PVE `/root/Projects/agent_k/apps/botanist-studio` 执行 `npx tsc --noEmit && npm run build` 均通过（`3592 modules transformed`，`4.29s` 产出 `dist/assets/index-YhzYgQX7.js`，退出码 `0`，`src/` 下无编译产物 `.js/.jsx`）。
   - 验证 PVE Vite 服务 `http://127.0.0.1:5178/src/widgets/TurntableStageWidget.tsx` 已实时热更新返回 `VIEWPORT_SIZE_OPTIONS`。
2. **交付追踪**：
   - 本地与 Mutagen 实时同步至 PVE `/root/Projects/agent_k`（暂未执行远程 git commit/push）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
