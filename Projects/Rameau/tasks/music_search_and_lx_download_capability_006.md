---
id: music_search_and_lx_download_capability_006
title: 独立搜歌与洛雪音源下载能力（CT 107 + YouTube）
status: completed
priority: high
tags:
- search
- lxmusic
- capability
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# 独立搜歌与洛雪音源下载能力（CT 107 + YouTube）

## 任务目标与背景
提供独立的搜歌与洛雪下载能力（不强绑 Worker 管线，便于单独验证与后续前端编排）：
- config.py / .env.example 新增 CT 107 内网服务地址（lx_music_api_url / qq_music_api_url / netease_api_url / lx_default_quality）及 downloads_dir
- services/music_search.py 实现三源搜歌（QQ 9502、网易云 9501、YouTube yt-dlp）、洛雪 /url 直链解析、音频流式下载落盘至 data/downloads/、以及 /lyric 歌词获取
- main.py / schemas.py 暴露独立接口：GET /api/v1/search/songs、GET /api/v1/music/resolve、POST /api/v1/music/download、GET /api/v1/music/lyric
- 编写完整单元测试（mock HTTP/yt-dlp）并在 PVE 上跑单测 + 一次真实内网搜歌/下载冒烟验证
参考知识库：kb/architecture_and_topology.md、kb/pve_ct107_music_services.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 全量测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v` → **`37 passed in 3.40s`**（含新增 11 个 `test_music_search.py` 离线单测与 API 测试；修复 4 处 ruff 提示并完善 `actual_quality`/`expire_at` 字段解析后 `ruff check src tests` → **`All checks passed!`**，`test_music_search.py` `11 passed in 0.32s`）。
   - PVE 109 → CT 107 (`172.16.51.7`) 内网真机冒烟：`search_tracks("晴天 周杰伦", source="qq")` 返回正版《叶惠美》`0039MnYb0qxYhV`（269s）；`resolve_lx_track_url("tx", "0039MnYb0qxYhV")` 返回 `高品音质 320K` 与过期时间；`fetch_lx_lyric` 返回 1419 字节完整 LRC 同步歌词。
   - `worker.py` 全程未改动，保持独立原子能力解耦。
2. **交付与环境流向**：
   - Commit SHA：`b847c05`（已从 PVE 推送至 `origin/main` -> `https://github.com/catclever/Rameau`）。
   - CT 107 服务拓扑已沉淀至 `kb/pve_ct107_music_services.md`。
