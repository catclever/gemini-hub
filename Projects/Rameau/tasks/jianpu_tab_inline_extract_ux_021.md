---
id: jianpu_tab_inline_extract_ux_021
title: 优化「简谱」标签：未提取时支持悬浮提示与一键触发提取
status: completed
priority: medium
tags:
- frontend
- ux
- jianpu
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 优化「简谱」标签：未提取时支持悬浮提示与一键触发提取

## 任务目标与背景
优化无简谱时的交互入口：将远在右上角的「提取人声与简谱」合并到谱面工具栏的「简谱」标签上，未提取时悬停弹出说明浮窗、点击可直接触发提取并原地显示实时进度；同时为无歌词时的「歌词」标签支持点击打开 LRC 补录弹窗。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：`Antigravity` `npx tsc --noEmit && npm run build` **0 errors**（1.54s，产出 `dist/assets/index-Blxh4des.js` 385.01 kB）；CT 107 重建完成（**18s**，后端层 100% 命中缓存），健康检查 `{"status":"ok","version":"0.1.0","db_ok":true,"queued_jobs":0}`。
- **交付与环境流向**：Commit `dc80d17` 已推送至 `origin/main` 并部署至 CT 107 `:9517`。
