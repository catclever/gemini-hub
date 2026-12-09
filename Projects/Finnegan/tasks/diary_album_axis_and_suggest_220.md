---
id: diary_album_axis_and_suggest_220
title: 实现日记卷内专辑切轴视图、散落态直达专辑与自动提议引擎
status: backlog
priority: medium
tags:
- diary
- album
- phase2
- frontend
session: null
---

## 目标
在一期「日记模块无预设样式注册机制（`seal` + `DiarySealRegistry` + 节气首例 + 预留 `detect` 与 `host.openAlbum` 契约）」落地后，实现二期的**卷内双轴切轴（日轴 ↔ 专辑轴）交互**、**散落态点击印章直达专辑**，以及**体例自动提议引擎（`detect`）**。

## 核心需求与交互契约
1. **统一专辑协议（`DiaryAlbumProvider` / `DiaryAlbumSpec`）**：
   - 支持已注册的日记样式通过 `album` 规则声明组织方式，同时允许独立维度的 `AlbumProvider` 注册接入（供后续 `#221` 地点/天气专辑复用）。
   - 支持三种原生轴形态：`cycle`（首尾成环，如 24 节气）、`series`（并列分辑，如旅记）、`stream`（单一长流，如梦记），并支持注册体覆盖自定义 `NavigatorComponent`。
2. **`host.openAlbum(...)` 接驳与双入口直达穿行**：
   - **聚焦态默认仍为日轴**（当日所有日记按时间排列）。
   - **激活 `host.openAlbum(albumRef)`**：一期已在注册组件契约中预留 `host.openAlbum`；二期正式在 `DiaryCardBody` / `UICard` 接通它——注册组件只要在自己的印章或任意入口元素上绑定 `on:click|stopPropagation={() => host.openAlbum(...)}`，即可同时实现：
     1. **散落态点击印章**：直接聚焦展开该卡片并直达对应专辑视角（点击卡片主体其他区域仍照常进日轴）；
     2. **日轴内点击单篇日记上的印章**：当前羊皮卷原地从编日轴切入专辑轴，顶栏切换为返回日轴按钮 + 专辑导航器（如 24 节气盘 / 分辑下拉）。
   - **专辑内反向回跳**：点击专辑中任意篇章的日期坐标，直接切回该日期的每日流。
3. **自动提议引擎（`detect`）**：
   - 一期在 `DiarySealRegistration` 中预留 `detect?: (ctx: DiaryDetectContext) => DiarySealSuggestion | null` 钩子；二期在 `:diary` 录入态的 `DiarySpatiotemporalBar` 中执行各注册体例的 `detect(ctx)` 规则（基于用户当前选定的 `timestamp` / `location` / `weather`，支持回溯补写时按历史日期判定，并补全 24 节气的 `detect` 天文/历法判定实现）。
   - **只做无打扰轻提议，绝不自动套用**：在钤印胶囊旁展示轻提示（如「此时正值大雪，盖印？」），单击采纳、忽略则照常写常规日记。
4. **OmniBar 检索联动（可选增强）**：
   - 扩展 `/diary` 命令支持按体例/印文筛选唤出对应专辑或卡片。

## 前置依赖
- 依赖一期「日记模块无预设样式注册机制（`seal` 协议 + 组件级 `DiarySealRegistry` + 节气首例 + 手动选择胶囊）」完成。
