---
id: diary_segment_weather_hybrid_245
title: 多时段日记分时段天气（封存落盘 + 旧日记按需补查）
status: completed
priority: medium
tags:
- diary
- geo
- weather
- backend
- frontend
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 多时段日记分时段天气（封存落盘 + 旧日记按需补查）

## 任务目标与背景
为单篇多时段日记增加分时段天气（新写封存落盘 + 旧日记打开时自动补查），复用 Host Freeze `Card.Meta` 无损透传机制：
1. 存储格式：在 `.diary.md` frontmatter 中使用可选字段 `segment_weather:`（映射 `"HH:00"` -> `{ condition, wmo_code, icon, temp_c, wind_speed_kmh, observed_hour, is_day }`），不修改 `Card` 核心字段，单时段/普通日记不写入。
2. 后端 `app_capture.go` (`CaptureDiary`)：当 `locMap` 含有效 `lat`/`lng` 且正文包含显式时段时，按时段代表小时去重（与主 `weather` 同小时直接复用），通过 `geo` 模块 `ActionProvider` 调用 `get_weather` 拉取各小时天气，写入 `segment_weather:` 并通过 `meta` 透传至事件（注意避免并发无界请求与未来时间查询）。补充 Go 单元测试。
3. 前端 `frontend/src/lib/diarySegmentWeather.ts`（纯函数 + 单测）与 `DiarySegmentTimeline.svelte` / `DiaryCardBody.svelte` / `SolarTermChapter.svelte`：
   - 优先读取 `card.meta?.segment_weather[hourKey]`（兼容 snake_case / camelCase 键）；
   - 次选若时段代表小时与主 `card.weather` 同小时则直接复用；
   - 否则若 `card.location` 含有效坐标，聚焦渲染时异步按 `(date, hour, lat, lng)` 去重缓存调用 `ExecuteModuleAction('geo', 'get_weather', ...)` 自动补查并点亮 `TimeWeatherEmblem`（不擅自改写旧文件，失败静默降级为纯昼夜天色）。

参考 KB：`~/.gemini/Projects/Finnegan/kb/architecture_modules.md`、`~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - `go test -v -count=1 . ./modules/diary/... ./modules/geo/...`：**114 / 114 passed, 0 failed**。
  - `cd /root/Projects/Finnegan/frontend && npm test`：**407 / 407 passed, 0 failed**（111 suites）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：**构建成功**（141 modules transformed，0 errors）。
- **交付与环境流向**：
  - PVE `/root/Projects/Finnegan` 已落地并通过 Mutagen 双向同步至 Mac `/Users/kael/Projects/Finnegan`（未 `git commit`，未打包 `/Applications/Finnegan.app`）。

- **macOS 本地打包与安装**：
  - 已随 `./scripts/build_finnegan.sh --all --install`（耗时 18s，退出码 0）完成打包、`"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
