---
id: diary_focus_scroll_to_clicked_entry_247
title: 修复聚焦日记时未自动定位到所点击篇目的问题
status: completed
priority: medium
tags:
- diary
- frontend
- bugfix
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 修复聚焦日记时未自动定位到所点击篇目的问题

## 任务目标与背景
修复从散落态点击某一天里的第 N 篇日记进入聚焦态时，羊皮纸默认停在当天第一篇而非所点击篇目的问题：
- 在 `frontend/src/components/cards/DiaryCardBody.svelte` 为 `.main-scroll-canvas` 绑定引用、为 `.diary-chapter` 添加 `data-entry-id={entry.id}`；
- 进入聚焦态（含 `card.id` 变化及 `refreshVaultCards()` 异步补齐同日更早篇目后）通过 `getBoundingClientRect()` 计算相对偏移并调用 `scrollCanvasEl.scrollTop = targetTop`（避免 `scrollIntoView` 误移动 3D 舞台外层视口）；
- 用户主动切换日期（`handleSelectDate`）时重置 `scrollTop = 0`，用户手动滚动（`wheel`/`pointerdown`）时取消自动定位防抢滚；
- 多篇同日时为当前点击篇目增加克制的 2px 赭石左侧定位指示。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - 确认 Mutagen 已将更新后的 `DiaryCardBody.svelte` 同步至 `/root/Projects/Finnegan`。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：构建成功（141 modules transformed，`dist/assets/index.50f99584.js` / `dist/assets/index.1333f58e.css`，耗时 2.02s，本次修改组件 0 warnings / 0 errors）。
- **交付与环境流向**：
  - PVE `/root/Projects/Finnegan` 与 Mac `/Users/kael/Projects/Finnegan` 已双向同步（暂未打包 `/Applications/Finnegan.app`，等待与 `#245` 一起打包验收）。

- **macOS 本地打包与安装**：
  - 已随 `./scripts/build_finnegan.sh --all --install`（耗时 18s，退出码 0）完成打包、`"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
