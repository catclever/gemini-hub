---
id: frontend_intonation_studio_ui_018
title: 构建交互式音准可视化工作室、麦克风录制与唱一句定调
status: completed
priority: high
tags:
- frontend
- intonation
- canvas
- audio
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 构建交互式音准可视化工作室、麦克风录制与唱一句定调

## 任务目标与背景
Phase 3 of Rameau Web Workbench & Pipeline (parent: frontend_web_workbench_and_pipeline_015).

实现交互式人声音准可视化工作室与「唱一句定调」（`frontend/src/components/IntonationStudio.tsx`、`PitchContourCanvas.tsx`、`VocalRecorder.tsx`、`utils/wavEncoder.ts`）：
1. 浏览器麦克风直录与音频文件上传：支持 Web Audio 实时电平表 + 计时 + 浏览器录音转标准 16kHz PCM WAV（`wavEncoder.ts`，跨 Safari/Chrome 零解码坑），同时支持上传本地清唱音频与本地录音试听播放。
2. 随曲「唱一句定调」（`POST /api/v1/songs/{id}/align-vocal` / `POST /api/v1/align/vocal`）：展示音域、匹配原曲片段（`matched_segment`）、置信度、推荐半音移调与目标调号，支持一键「应用此移调并返回弹唱谱」联动全局 Key Bus。
3. 交互式音准分析与音高曲线画布（`POST /api/v1/songs/{id}/analyze-intonation` / `POST /api/v1/analyze/intonation`）：
   - 高清高分屏 `<canvas>` 绘制 `contour_points`（~20Hz）：Y 轴双刻度（MIDI 音名 + 首调简谱 `1 2 3 4 5 6 7` 水平参考线），渲染目标音高带（`expected_midi`）与实际演唱曲线（`sung_midi`），按偏差动态着色（铜绿 `#2F6E62` 准 / 琥珀 轻偏 / 酒红 `#722F37` 跑偏）；支持缩放、悬停十字准星 tooltip、同步录音播放游标与点击曲线跳转试听。
   - **纯前端零延迟容差档位切换**：`严格 (±25c)` / `练唱 (±35c)` / `宽松 (±40c)`，即时重算准音率、曲线着色与音符状态徽章，无需重跑推理。
   - 遵循后端语义：`key_scale` 默认关闭自动起调偏移补偿（A4=440Hz），`reference_dtw` 默认开启补偿，清晰展示 `tuning_offset_cents` 并允许用户手动切换重测。
   - 完整诊断 KPI 卡片、Top 问题偏差亮点（点击直接定位曲线并试听该 2 秒片段），以及可折叠无障碍语义逐音明细表（`<table>`）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：PVE `cd /root/Projects/Rameau/frontend && npx tsc --noEmit && npm run build` **0 errors**（built in 1.69s，产物 `frontend/dist/index.html` 0.42 kB、`dist/assets/index-B-inpqq6.css` 43.50 kB、`dist/assets/index-DLMweHEx.js` 378.72 kB）。
- **交付与环境流向**：PVE `main` Commit `77e7271`（7 files changed, +3307/-82），涵盖 16kHz PCM WAV 麦克风直录、高分屏双刻度简谱 Canvas 音高曲线、前端零延迟三档容差切换、问题片段回听及唱一句定调全局联动。
