---
id: sheet_measure_mode_syllable_snap_and_standard_rhythm_025
title: 升级标准简谱时值排版、音节吸附与按小节等速视图切换
status: completed
priority: high
tags:
- frontend
- jianpu
- barlines
- typography
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 升级标准简谱时值排版、音节吸附与按小节等速视图切换

## 任务目标与背景
Phase A 乐谱视觉与排版升级（frontend/src/components/ChordSheetView.tsx + index.css）：
1. 传统标准简谱时值排版：用正下方单/双减时线替代 ASCII _/=，清晰圆点附点 • 与标准增时线 -，并在音符角标/悬停卡片中标注标准分数时值（1/1 全音符、1/2 二分、3/8 附点四分、1/4 四分、1/8 八分、1/16 十六分）。
2. 连字符音节拆解与逐音符吸附：英文同时按空格与连字符拆为独立音节（Pia-pia-pia-no -> Pia- / pia- / pia- / no），中文按字拆分；行内存在 jianpu_notes 时按音符起始位置吸附对齐，让每个音节精准落在对应音符下方。
3. 强化小节视觉 + 视图模式切换：默认保留「按乐句排版」，强化竖直小节线、奇偶小节微弱交替底色与醒目 M1/M2 标牌；新增工具栏切换开关「按乐句 / 按小节 (2小节/行、4小节/行)」等速乐谱模式（每行总时长完全一致、游标匀速推进、小节线跨行垂直对齐）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：`npx tsc --noEmit && vite build` **0 errors**（1.65s，1643 modules transformed，`dist/assets/index-CGOPZKfC.js` 408.46 kB）；CT 107 容器重建完成（22s，后端层 100% 命中缓存），健康检查 `{"status":"ok","version":"0.1.0","db_ok":true,"queued_jobs":0}`。
- **交付与环境流向**：Commit `c5dd5c8`（新增 `frontend/src/utils/sheetLayout.ts`，更新 `ChordSheetView.tsx`）已推送至 `origin/main` 并在 CT 107 `:9517` 上线生效。
