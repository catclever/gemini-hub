---
id: fix_tabula_strictmode_sample_switch_and_layout_016
title: Fix Tabula StrictMode sample switching freeze and stage CSS clipping
status: completed
priority: high
tags:
- tabula
- bugfix
- strict-mode
- layout
session: conversation://4e1d2284-a494-49ec-af18-d2cad189ea5b
---

# Fix Tabula StrictMode sample switching freeze and stage CSS clipping

## 任务目标与背景
修复 Tabula 在浏览器 Vite 开发模式（React 18 StrictMode 双挂载）下切换 Sample B 无效（盘面冻结在 Sample A）的生命周期 bug，并修复舞台右侧裁切与 Sample A 手牌溢出裁切问题。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证
- `libs/tabula-atoms`: `npm run typecheck` (0 errors) · `npm test` (**18/18 passed**, 2 files, 1.22s) · `npm run build` PASS (`dist/tabula-atoms.js` 80.10 kB, `dist/tabula-atoms.umd.cjs` 40.30 kB)
- `libs/tabula-runtime`: `npm run typecheck` (0 errors) · `npm test` (**12/12 passed**, 4 files, 1.43s，含新增 `React.StrictMode` 双挂载回归用例) · `npm run build` PASS (`dist/tabula-runtime.js` 32.76 kB, `dist/tabula-runtime.umd.cjs` 24.50 kB)
- `apps/tabula`: `npm run typecheck` (0 errors) · `npm test` (**5/5 passed**, 2 files, 1.90s，含新增 `<React.StrictMode>` 切换 Sample A -> Sample B 集成用例) · `npm run build` PASS (715 modules, 1.72s) · 0 个 `src/*.js`
- 真实浏览器（Chromium Headless + Vite Dev Server `StrictMode`）：实测点击 `Sample B: Hex-Grid Conquest` 后 `boardCount: 1, cardCount: 0, tokenCount: 3`，且 `dev_sample_a.png` / `dev_sample_b.png` 右侧 `Vael HP`、底部手牌与区域标题无裁切/遮挡。

### 2. 交付与环境流向
- Submodule `libs` (`Antigravity:/root/Projects/agent_k/libs`, branch `main`) Commit: `d0b0a63` (4 files, +36/-6)
- Main Repo (`Antigravity:/root/Projects/agent_k`, branch `main`) Commit: `092d67e` (5 files, +28/-4)
- 所有测试临时端口（`5179`/`45179`）均已关闭（`ALL_TABULA_PORTS_FREE`），按需等待指令后再拉起预览服。
