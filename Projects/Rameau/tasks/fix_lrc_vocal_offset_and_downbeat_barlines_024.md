---
id: fix_lrc_vocal_offset_and_downbeat_barlines_024
title: 修复小节线强拍错位与 LRC 歌词-人声时间漂移对齐 Bug
status: completed
priority: high
tags:
- bugfix
- alignment
- barlines
- lyrics
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 修复小节线强拍错位与 LRC 歌词-人声时间漂移对齐 Bug

## 任务目标与背景
修复实测暴露的两个对齐核心 Bug：
1. 小节线强拍相位校准：结合 librosa beat_track 拍点与 Chordino 和弦切换时间点选出 4/4 真正强拍（Downbeat）相位并折回第一小节起点，修复原本 M1 落在第 2 小节（1.90s）导致 4 小节前奏与主歌入唱小节号错位的问题。
2. LRC 歌词与真实人声自动校准 + 手动微调：利用已分离的 vocals.wav 人声能量包络（或 vocal_pitch.npy 有声帧）与 LRC 歌词时间窗口做 1D 互相关（±5s），自动识别并修正网源 LRC 全局时间漂移（如实测 QQ 歌词晚 1.3s 导致第一句人声落进前奏行），在 GET /songs/{id}/sheet 透出 lyric_offset_sec 并在前端工具栏提供 ±0.2s 微调与持久化保存；同时优化 requantize 的音频读取内存（float32）确保 512MiB API 容器稳健运行。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 后端：`uv run ruff check src tests` **All checks passed**，`uv run pytest` 全量通过（含 `test_chord_sheet.py` 与 `test_worker_pipeline_and_workbench_api.py` 22/22 passed in 3.94s）；前端 `npx tsc --noEmit && npm run build` **0 errors**。
  - CT 107 线上《I Am the Music Man》重算实测（完美对齐）：
    - 自动校准 **`lyric_offset_sec = -1.1s`**，强拍锁定 **`beat_offset_sec = 1.3702s`**（`C@3.44/M2@3.51`、`G7@11.98/M6@12.05`、`C@22.66/M11@22.73`、`C@26.94/M13@27.00`、`Am7@29.07/M14@29.14`、`C@31.21/M15@31.28`，全曲和弦强拍误差 ≤70ms）。
    - 第 `[0]` 行纯前奏：`0.46–8.32s`，**`notes=0`、`jp=None`**，精确包含 **`M1 / M2 / M3 / M4` 4 个小节**。
    - 第 `[1]` 行主歌 1：`8.32–10.64s`（匹配真实人声 `8.25s` 开口），`M5@9.915s`，`"I am the music man"`。
    - 第 `[9]` → `[10]` 行尾奏自动剥离：`Pia-pia-no` 在 `27.59s` 收尾，`27.59–31.87s` 自动切分为 `Interlude`（`M14 / M15`，`notes=0`），主歌 2 精准落回 **`31.87s`**（匹配真实人声 `31.85s`，误差 20ms）。
- **交付与环境流向**：Commits `1bd6db9` + `b0f7f53` 已推送至 `origin/main` 并在 CT 107 `:9517` 重建生效，看板任务 `024` 闭环。
