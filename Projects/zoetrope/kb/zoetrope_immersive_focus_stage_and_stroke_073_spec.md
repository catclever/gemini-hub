---
title: Zoetrope 单屏沉浸聚焦舞台、C+A 直划战损与单件衣物微操控规范 (#073)
description: '#073 Immersive single-screen focus stage spec: collapsed-by-default
  right slide-out drawer, C+A direct stroke damage (angle/length mapping + preview
  canvas + 40-step undo), single-garment focus micro-bar with symmetric left/right
  sock/shoe/glove toggles, and brush micro-capsule.'
date: '2026-12-25'
---

# Zoetrope 单屏沉浸聚焦舞台、C+A 直划战损与单件衣物微操控规范 (#073)

- **生效日期**：2026-12-25
- **核心模块**：`web/index.html`、`web/styles.css`、`web/damage_stamps.js`、`web/damage_controller.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/wardrobe_controller.js`、`web/ui_bindings.js`、`web/player.js`

---

## 1. 默认纯净单屏聚焦 + 右侧按需滑出抽屉
- **`this.inspectorOpen = false`（默认单屏居中）**：`.workspace-grid` 携带 `data-inspector-open="false"` 与 `.inspector-collapsed`（居中 hero 舞台 `max-inline-size: 960px`，画布框 `min(680px, 68vh)`）；右侧 `#inspector-panel` 作为毛玻璃抽屉按需滑入并配 `#inspector-close-btn`（`✕ 收起`），内部 DOM 零删除、事件绑定完整保留。
- **防误触触发策略**：`setInspectorTab(tabId, { syncTool, openDrawer })` 保持向后兼容——Dock 切 `👗`/`⚔️`/`🖌️` 维持单屏聚焦（仅切上方上下文微条），点击微条上的 `🛍️ 加衣/换装` / `💎` / `⚙️` / `⋯ 进阶` 或 Dock `🎬` 时才滑出右侧抽屉；`Escape` 逐层关闭浮层 → 抽屉 → 清除选中单件衣物。

## 2. `⚔️ 战损`：C+A 沉浸直划 + 撤销栈
- **纯函数 `computeStrokeDamageParams`（`web/damage_stamps.js`）**：轻点（`< 10px`）原位落小破口/印章；拖拽划线以中点 `(midX, midY)` 为落点、`atan2(dy, dx)` 为裂口角度、`clamp(0.08 + lenPx/min(W,H)*0.42, 0.08, 0.34)` 为裂口尺寸。
- **实时预览层**：`.stage-frame` 内叠加 `pointer-events: none` 的 `#damage-stroke-preview-canvas`，绘制实时红/青预览轨迹与中点准星，零 WebGL 状态污染；松手经 16-bit Reverse-Z 命中并保持已有破口双层穿透。
- **撤销栈**：`damage_controller.js` 维护 `this._damageUndoStack`（上限 40）与 `undoLastDamage()`，覆盖印章、伤痕与全清操作。
- **极薄悬浮胶囊 `#stage-damage-mini-bar`**：`4` 形态快切（`划痕/撕裂/泼水/伤痕`）+ 一键湿身滑条 `#stage-quick-wet-slider` + 预设下拉 `#stage-damage-preset-select` + `↩️` 撤销 + `🧹` 清空 + `⋯` 进阶滑出完整 `#drawer-damage`。

## 3. `👗 衣物`：单件聚焦微条（`#stage-cloth-focus-bar`）+ 对称左右独立穿脱
- **未选中态**：展示在穿衣物紧凑小药丸 + 右侧固定 `🛍️ 加衣/换装`、`💎`、`⚙️`。
- **选中某 1 件态**（点/拖舞台衣服或点药丸自动聚焦）：`←` 返回 + `36×36` 懒加载 3D 迷你图 + 名称 + 仅该件专属的连续撩起/褪下（含前/后与平/左/右方向）及脱下/穿回 + `🛍️ 换装`（带槽位预筛选）+ `⋯`；原地 DOM 同步保证拖拽滑条不中断。
- **对称件左右独立 Morph（零 GLB 重导、零采样器增加）**：复用 `live_parts_index.json` 既有 `state_hide_left` / `state_hide_right` / `state_slouch_one` / `state_slouch_both` / `state_ankle_bunched` / `state_wrist_slouch`——`live_gbuffer.js` 提供 `getSymmetricSideCapabilities` 与 `computeSymmetricSideMorphOverrides`（排除 `hide_left`/`hide_right` 误触发重力垂坠），`live_stage_controller.js` 暴露 `getLayerSymmetricSideInfo` / `setLayerSideState` / `toggleLayerSide`，覆盖 `legwear_overknee_socks`、`footwear_mary_janes` 与 `gloves_fingerless`。

## 4. `🖌️ 涂鸦` 单屏极薄胶囊
- `#stage-brush-mini-bar` 新增 `#stage-brush-more-btn`（`⋯ 进阶`），平时单屏居中涂鸦，按需滑出右侧 `#drawer-doodle-cel`。
