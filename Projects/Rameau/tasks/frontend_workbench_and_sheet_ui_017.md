---
id: frontend_workbench_and_sheet_ui_017
title: 搭建前端一体化工作台、双轨入库与三行交互弹唱谱
status: completed
priority: high
tags:
- frontend
- react
- workbench
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 搭建前端一体化工作台、双轨入库与三行交互弹唱谱

## 任务目标与背景
Phase 2 of Rameau Web Workbench & Pipeline (parent: frontend_web_workbench_and_pipeline_015).

搭建 Rameau 一体化前端 Web 工作台（`frontend/`，Vite + React 19 + TypeScript + Tailwind CSS）：
1. 视觉与布局：勃艮第酒红 `#722F37` / `#933C46`、铜绿 `#2F6E62`、暖纸白 `#FAF7F2`；一体化工作台（左侧可折叠曲库+双轨搜歌/入库栏 + 右侧「弹唱谱 / 音准练唱」双视图 + 底部吸底全局播放器），遵循 Modern Web Guidance（紧凑顶栏/底栏、原生 `<button>` 与语义地标、`:focus-visible` 高对比度轮廓、`prefers-reduced-motion`、无障碍 live region）。
2. 双轨入库与曲库：联网搜歌（默认 QQ 音乐 `qq`/`tx`，可切网易云/YouTube/全部）一键走 `lx://` 极速导入、本地音频上传、ChordPro 文本速查、实时任务进度轮询、LRC 歌词粘贴补录、曲目删除。
3. 弹唱看谱工作台：全局 Key/Capo 状态总线（原调→目标调 ±1 / 下拉、调号升降号、智能 Capo 推荐芯片）、按需点击「提取人声与简谱」按钮触发 `POST /songs/{id}/extract-vocals` 并轮询进度、三行交互弹唱谱（和弦+首调简谱+歌词独立开关；移调仅更新 `1=<目标调>`；播放实时高亮当前句与当前和弦并支持点击跳转）、和弦指法交互（和弦悬停/点击浮窗 Hover Popover + 底部可折叠「当前高亮和弦」迷你指法条，三乐器切换 + Web Audio 和弦试听，不铺顶部指法墙）。
4. 全局吸底播放器：支持原曲/纯伴奏/纯人声三轨切换（`/songs/{id}/stems/{stem}`）、进度条/AB段循环/倍速、ChordPro/Text/HTML 导出。
5. 开发期 Vite 代理 `/api`（默认 `http://127.0.0.1:8000`），生产期 `npm run build` 输出至 `frontend/dist` 供 FastAPI 同端口托管。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：PVE `cd /root/Projects/Rameau/frontend && npx tsc --noEmit && npm run build` **0 errors**（1639 modules transformed，产物 `frontend/dist/index.html` 0.42 kB、`dist/assets/*.css` 36.62 kB、`dist/assets/*.js` 318.31 kB）。
- **交付与环境流向**：PVE `main` Commit `6a2bc42`（19 files changed, +7559），`frontend/node_modules/` 与 `frontend/dist/` 保持 gitignore 与 Mutagen 忽略。
