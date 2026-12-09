---
id: diary_gbt28591_wind_scale_and_inline_relocate_bar_190
title: 日记风力等级对齐国标 GB/T 28591-2012 及重定位按钮内联顶部搜索栏
status: completed
priority: medium
tags:
- diary
- geo
- ux
session: c1672485-6e37-4151-b40f-453866902a63
---

# 日记风力等级对齐国标 GB/T 28591-2012 及重定位按钮内联顶部搜索栏

## 变更概述
依据国家标准 GB/T 28591-2012《风力等级》与和风天气规范统一前后端风力等级判定与气泡提示（0-3级 <20km/h 保持晴/云天象，4级和风 >=20 ~ 9级+烈风 >=75 依次切换风象纹章并展示准确风级文案），并将地理下拉面板的重新获取定位按钮从独立底行内联移入顶部搜索框左侧。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `GOCACHE=/tmp/finnegan-gocache go vet ./modules/geo/... ./modules/diary/...`：通过（0 warnings/errors）。
  - `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...`：全部通过（`Finnegan/modules/geo` 13/13 PASS，含 `TestMapWMOCodeToCondition_WindPriority` 覆盖 2级轻风/3级微风保持晴云及 4级和风~9级+烈风阈值；`Finnegan/modules/diary` 4/4 PASS）。
  - `cd frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts src/lib/stageDecay.test.ts`：24/24 PASS（3 suites，含 `formatBeaufortWindLabel` 与 `resolveTimeWeatherEmblem` GB/T 28591-2012 分级验证）。
  - `cd frontend && npm run check`：针对本次修改的 `DiarySpatiotemporalBar.svelte`、`TimeWeatherEmblem.svelte`、`diaryGeo.ts` 0 errors / 0 warnings（全仓其余预设 `.ts` 后缀报错为既有无关错误）。
- **交付状态**：本地工作区 `/Users/kael/Projects/Finnegan` 已更新（未本地构建/未推送远端）。
