---
id: diary_location_weather_albums_221
title: 将日记地点与天气维度接入统一专辑系统（足迹专辑与天象专辑）
status: backlog
priority: low
tags:
- diary
- album
- geo
- weather
- phase2
session: null
---

## 目标
复用二期 `diary_album_axis_and_suggest_220` 建立的统一「日记专辑 (`DiaryAlbumProvider`)」协议，将日记自带的两个时空维度——**地点 (`location`)** 与 **天气/天象 (`weather`)**——也注册为原生专辑提供者，实现跨日期的“同一地点写过的所有日记”与“同一天气写过的所有日记”的卷内浏览。

## 核心需求与交互契约
1. **地点专辑 (`location` AlbumProvider)**：
   - 轴形态：`series`（并列分辑），按已保存据点 (`placeId` / `name`) 或标准化区域 (`region`) 归组（复用 `formatDiaryCardLocation` 归一化逻辑），组内按时间正序或倒序排列并显示日期与天气坐标。
   - 入口联动：在散落态与日轴章节中，点击 `📍 地点徽章` 可直接打开该地点的日记专辑（如「书房」或「京都」历次手记），并可通过顶栏分辑选择器切换其他去过的地点。
2. **天气/天象专辑 (`weather` AlbumProvider)**：
   - 轴形态：`cycle` 或 `series`，按天气状况归组（晴 / 云 / 雨 / 雪 / 雾 / 风 / 雷 / 夜空等，结合 `TimeWeatherEmblem` 条件映射），支持浏览如「历年下雪天写的日记」「所有雨夜手记」。
   - 入口联动：在散落态与日轴章节中，点击 `TimeWeatherEmblem` 天象徽记可直接打开对应天气专辑。
3. **零侵入复用**：
   - 完全复用 `DiaryCardBody` 的卷内双轴切换、专辑导航器及「点击日期跳回当日流」交互，不单独造第二套视图容器。

## 前置依赖
- **强依赖**：`diary_album_axis_and_suggest_220`（日记卷内专辑切轴视图与统一 `DiaryAlbumProvider` 协议）。
