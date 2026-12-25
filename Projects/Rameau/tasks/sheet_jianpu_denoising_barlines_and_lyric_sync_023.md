---
id: sheet_jianpu_denoising_barlines_and_lyric_sync_023
title: 人声简谱去噪提纯、标准小节线与歌词时间轴对齐升级
status: completed
priority: high
tags:
- jianpu
- barlines
- alignment
- backend
- frontend
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 人声简谱去噪提纯、标准小节线与歌词时间轴对齐升级

## 任务目标与背景
升级简谱识别提纯、标准小节线与歌词时间轴对齐：
1. 简谱去噪提纯（quantizer.py）：增加基于 vocals.wav 的相对 RMS 人声能量门限（过滤前奏/间奏器乐串音）；抑制装饰音/碎音与孤立八度跳变（min_note_sec 0.13s、7 帧中值滤波、吸收 <0.14s 半音过渡滑音、合并无强起音的相邻同音高碎片）；提供可选 detail_level（clean/detailed）及按需 1 秒重算接口（复用已缓存 vocals.wav + vocal_pitch.npy）。
2. 标准小节线（quantizer.py / worker.py / chord_sheet.py / schemas.py / main.py / ChordSheetView.tsx）：利用 librosa.beat.beat_track 计算 tempo_bpm 与 beat_offset_sec（极速模式也能算），在 AlignedChordSheetResponse / SheetLineResponse 中透出 tempo_bpm、time_signature、beat_offset_sec 与每行 barlines（[{time_sec, bar_number}]），前端绘制竖直小节线、小节号（M1/M2...）与拍点细刻度。
3. 歌词时间对齐修复（chord_sheet.py / ChordSheetView.tsx）：当歌词行后半段存在 >=2.0s 无人声长尾间奏时自动切分为独立 Interlude 行；前端将歌词按英文词/中文字在有效演唱区间均匀分布，使其自然落于音符/和弦与推进游标正下方。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - PVE 开发验证：`ruff check src tests` **All checks passed**，全量 `pytest`（含新增 332 行去噪/小节线/间奏剥离/requantize 单测）全通；前端 `npx tsc --noEmit && npm run build` **0 errors**（1.84s）。
  - CT 107 线上真实曲目《I Am the Music Man》重算前后实测对比：
    - 总音符数：**429 → 245**（减少 **43%** 碎音与装饰音）
    - 第 1 行 `I am the music man`：`9` 碎片 → **`5`** 主音（`3 5_ 3= 5= 4_`）
    - 第 2 行 `I come from down your way`：`7` 音含误跳 `6'=` → **`6`** 音（`3_ 2_ 5= 5_ 5_ 6=`，孤立八度误跳消除）
    - 第 3 行 `And I can play`：`9` 碎片 → **`3`** 主音（`5 5, 6,=`）
    - 标准小节线精确落点：`tempo_bpm=112.35`，`4/4`，`beat_offset_sec=1.9042`（每 4 拍 `2.136s` 精确生成 `M1@1.904`, `M2@4.040`, `M3@6.177`, `M5@10.449`...）
- **交付与环境流向**：Commit `a4e2d50` 已推送至 `origin/main` 并在 CT 107 `:9517` 重建生效（38s），且已调用 `POST /api/v1/songs/{id}/requantize?detail_level=clean` 更新线上数据。
