---
id: diary_scattered_mini_timeline_polish_242
title: 优化多时段日记散落态为极简双列微时间轴
status: completed
priority: medium
tags:
- diary
- frontend
- ux
- design
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 优化多时段日记散落态为极简双列微时间轴

## 任务目标与背景
优化多时段日记在散落态（204×194）的羊皮纸视觉呈现：
1. 移除顶部生硬的 `3 时段` 边框胶囊，保持右上角天象徽章干净独立；
2. 新增 `frontend/src/components/cards/DiaryScatteredTimeline.svelte` 并在 `DiaryCardBody.svelte` 散落态中接入：渲染极简双列微时间轴（最多展示前 2 个显式/序言时段，左列 `tabular-nums` 赭石色细时间 + 细虚线竖轴，右列 2 行/1 行克制摘要，超出时底部极淡展示 `余 N 段`）；
3. 保持 `204×194` 尺寸、单时段/无时段旧日记样式不变，并兼容有缩略图时的右内边距避让。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - 确认 Mutagen 已将 `DiaryScatteredTimeline.svelte` 与更新后的 `DiaryCardBody.svelte` 同步至 `/root/Projects/Finnegan`。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：构建成功（140 modules transformed，`dist/assets/index.19bdf2b8.js` / `dist/assets/index.3aaa43e3.css`，耗时 2.02s，本次新增/修改组件 0 warnings / 0 errors）。
  - 未修改 `src/lib/*.ts` 纯逻辑（沿用前一轮 401/401 单测结果）。
- **交付与环境流向**：
  - PVE `/root/Projects/Finnegan` 与 Mac `/Users/kael/Projects/Finnegan` 已双向同步（暂未执行 `git commit` 或打包 `/Applications/Finnegan.app`）。

- **macOS 本地打包与安装**：
  - 执行 `./scripts/build_finnegan.sh --all --install`（耗时 46s，退出码 0）：主程序 `Finnegan.app`（20M）与 `curio.plugin` / `agora.plugin` 已通过 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
