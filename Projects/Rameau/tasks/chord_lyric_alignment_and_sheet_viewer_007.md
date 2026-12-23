---
id: chord_lyric_alignment_and_sheet_viewer_007
title: 和弦歌词对齐与多格式看谱/导出能力（ChordPro / Text / HTML）
status: completed
priority: high
tags:
- chord-sheet
- lrc
- export
- viewer
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# 和弦歌词对齐与多格式看谱/导出能力（ChordPro / Text / HTML）

## 任务目标与背景
在 T3 之前实现独立的和弦-歌词对齐与多格式看谱/导出能力：
- music_theory.py 新增吉他 Capo 0-7 智能推荐算法（开放和弦占比最高、大横按最少）
- services/chord_sheet.py 实现 LRC 解析（含 [offset]、多时间戳、制作人员元信息过滤）、时间轴对齐（默认 0.12s 单帧吸附以保护真实弱起拍、英文单词边界与中文双字宽对齐、Intro/Interlude/Outro 识别、无歌词纯和弦谱降级）
- 同一对齐模型支持 4 种输出：JSON、ChordPro (.cho)、两行等宽纯文本（CJK 双字宽对齐）、自包含交互 HTML 看谱页（勃艮第 #722F37 主题、浏览器内实时 ±1 移调与 Capo 切换、时间戳悬停提示、打印/PDF 友好）
- 暴露独立路由 POST /api/v1/sheets/align 与 GET /api/v1/songs/{song_id}/sheet
- 编写单测并用真歌 Rudolph_Children 导出真实 .cho / .txt / .html 看谱验证
参考知识库：kb/architecture_and_topology.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 全量单测：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v` → **`45 passed in 2.81s`**（含 8 个新增 `test_chord_sheet.py` 测试：Capo 0-7 推荐、LRC 解析与制作人员过滤、`0.12s` 单帧紧吸附与弱起拍保护、英文单词边界与中文双字宽对齐、HTML 主题与 XSS 防护、`/api/v1/sheets/align` 与 `/api/v1/songs/{id}/sheet` 全格式验证）。
   - 修复 3 处 ruff 风格提示及 `transpose_chord(..., semitones=0)` 同音异名拼写规范化（`Ab Major` 下 `C#` 自动转 `Db`）后：`uv run ruff check src tests` → **`All checks passed!`**，`test_chord_sheet.py` + `test_chords_pipeline.py` **`16 passed in 2.40s`**。
   - 真歌导出验证：已用真实 320K 歌曲 `Rudolph (Children's)`、`Rudolph (手嶌葵)`、`The Wheels on the Bus (Ditty Do Crew)` 导出 `.cho` / `.txt` / `.html` 并同步副本至本地 scratch 目录供直接审阅。
2. **交付与环境流向**：
   - Commit SHA：`927d610`（已从 PVE 推送至 `origin/main` -> `https://github.com/catclever/Rameau`），`worker.py` 未改动。

### v2 增量：HTML 挂载音频播放器与实时歌词/和弦高亮联动
1. **质量与功能验证**：
   - PVE 全量测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v && /root/.local/bin/uv run ruff check src tests` → **`47 passed in 3.07s`**，**`All checks passed!`（0 errors）**（新增 `render_html_sheet(..., audio_src=...)` 音频条、安全协议校验、实时高亮与点击跳转 JS、`/api/v1/songs/{id}/audio` `FileResponse` Range 播放及 `/sheet?format=html` 自动挂链测试）。
2. **交付与环境流向**：
   - Commit SHA：`0d6af91`（已推送 `origin/main`）。
   - 已重新导出 3 份带同目录 `./*.mp3` 联动的交互 HTML（`rudolph_children.html` / `rudolph_aoi.html` / `wheels_dittydo.html`）连同 3 首 MP3 拷至本地 `scratch/exports/` 供直接试听验收。
