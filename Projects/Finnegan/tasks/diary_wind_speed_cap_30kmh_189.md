---
id: diary_wind_speed_cap_30kmh_189
title: Lower 5-tier diary wind speed range to 8~30 km/h
status: completed
priority: medium
tags:
- weather
- geo
- diary
session: c1672485-6e37-4151-b40f-453866902a63
---

## 改动摘要
将手账天气风速 5 档分级的上限由 48 km/h 下调至 30 km/h，贴合城市与海滨日常体感风力：
- `modules/geo/weather.go` (`mapWMOCodeToCondition`) & `frontend/src/lib/diaryGeo.ts` (`resolveWindTier`, `getWeatherType`):
  - `>= 30 km/h` → 狂风
  - `>= 24 km/h` → 大风
  - `>= 18 km/h` → 劲风
  - `>= 13 km/h` → 清风
  - `>= 8 km/h` → 微风
  - `< 8 km/h` → 晴 / 多云
- `frontend/src/components/cards/TimeWeatherEmblem.svelte`: tooltip 风速显示下限由 `10 km/h` 调整为 `6 km/h`。
- 同步更新 `modules/geo/module_test.go` 与 `frontend/src/lib/diaryGeo.test.ts` 用例。

## 验证结论
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/...`: `Finnegan/modules/geo` 13/13 PASS（`TestMapWMOCodeToCondition_WindPriority` 全过）。
- `cd frontend && node --test src/lib/diaryGeo.test.ts`: 13/13 PASS（3 suites 全过）。
