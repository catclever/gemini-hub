---
id: search_song_streaming_preview_020
title: 搜歌列表新增流式试听代理与前端试听控件
status: completed
priority: high
tags:
- music-search
- preview
- backend
- frontend
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 搜歌列表新增流式试听代理与前端试听控件

## 任务目标与背景
新增搜歌流式试听能力：后端 GET /api/v1/music/preview（透传 Range、默认 128k、不落盘不暴露/不缓存签名 URL，支持 QQ/网易云及 YouTube）；前端 Sidebar 搜歌结果行增加试听播放/暂停按钮与迷你进度条，并与 BottomPlayer 互斥播放。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 后端：`uv run ruff check src tests` **All checks passed**；`uv run pytest tests/test_music_search.py` **12 passed in 0.54s**（含新增 Range 206 流式代理与防泄露签名 URL 单测）。
  - 前端：`npx tsc --noEmit && npm run build` **0 errors**（1.74s）。
  - CT 107 实测：`GET /api/v1/music/preview?source=tx&song_id=0039MnYb0qxYhV&quality=128k`（`Range: bytes=0-2047`）返回 **`HTTP/1.1 206 Partial Content`**，`content-range: bytes 0-2047/4317292`，`cache-control: no-store`，`content-type: audio/mpeg`，不落盘不暴露签名链接；双容器内存 `50.75 MiB + 30.24 MiB` = **`80.99 MiB`**。
- **交付与环境流向**：Commit `5ce98d9` 已推送至 `origin/main` 并在 CT 107 `/opt/stacks/rameau/` 重建生效（37s 完成）。
