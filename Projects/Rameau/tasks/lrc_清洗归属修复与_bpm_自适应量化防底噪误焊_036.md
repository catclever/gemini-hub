---
id: lrc_清洗归属修复与_bpm_自适应量化防底噪误焊_036
title: LRC 清洗归属修复与 BPM 自适应量化防底噪误焊
status: completed
priority: medium
tags: []
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# LRC 抬头过滤与跨句音符唯一归属 + BPM 自适应量化与防底噪误焊

## 目标
承接 `Zoom Zoom Zoom` 与 `I Am the Music Man` 的联合诊断，落地两类跨歌曲通用修复：
1. **LRC 清洗、偏移纠偏与跨句音符唯一归属**（`chord_sheet.py`、`jianpu.py`、`main.py`）：
   - 过滤 LRC 开头纯标题/制作信息行（如 `歌名 - 歌手`、`词：`、`曲：` 等元数据抬头），还完整前奏给主旋律；
   - 将 `estimate_lrc_vocal_offset` 最小自动纠偏门限从 `0.20s` 放宽至 `0.12s`（且在 `/requantize` 时若非用户手动覆盖则同步刷新自动 `lyric_offset_sec`）；
   - 将 `filter_line_jianpu_notes` 改为按音符中点严格唯一归属（`line_start <= midpoint < line_end`），彻底杜绝跨句边界音符在相邻两句重复出现或被前一句抢走。
2. **量化器声学补强**（`quantizer.py`）：
   - `clean` 模式下 `min_note_sec` 按 BPM 温和自适应（`clamp(11.5 / tempo_bpm, 0.085, 0.12)`），避免 129 BPM 快歌 `0.09–0.11s` 清晰元音（如 `Just`、`So`）被写死门限误删，并对极响亮高置信短音节（如 `like`）做防挖洞保护；
   - 收紧 `_suppress_octave_jump_segments` 的三倍泛音折返条件：仅对 `≥0.06s` 且具备真实人声能量与置信度（`conf ≥ 0.60`、`rms ≥ 0.20 * p90_rms`）的持续亮元音做 `+19` 半音折返，杜绝静音底噪帧跨停顿间隙将两字误焊在一起。

## 验证结论
- **质量验证**：
  - PVE `Antigravity`：`uv run ruff check src tests` 0 errors；`uv run pytest tests/test_jianpu.py tests/test_chord_sheet.py tests/test_arrangement_layers.py -q` 全量通过（`39 passed` + 收紧调校后 `test_jianpu.py` `22 passed in 7.18s`，含新增跨句中点唯一归属与三倍泛音防静音底噪误焊两项回归单测）。
  - CT 107 双曲热重算实测：
    - **`Zoom Zoom Zoom`**（`5c87ea43-785f-4404-9996-08d6bd690a2d`, `129.2 BPM`, `D Major`）：
      - 开头 `0.75s` QQ 音乐 LRC 标题行 `"Zoom Zoom Zoom(We're Going To The Moon) - Kids Party Ambience"` 正确归入 `credits`，恢复完整前奏；
      - 全部 4 组 `Zoom zoom zoom`（`L01 / L03 / L07 / L09 / L14`）精准还原为 **`1 · 3 · 5`**，跨句重复 `6` 彻底清零；全部 `We're going to the moon` 精准还原为 **`6 · 5 · 4 · 3 · 2 · 1`**；
      - `L05 "So if you'd like to take a trip"` 补齐中间 `0.28s` 黑洞，完整输出 **8 音**（`6 5 6 6 4 5 5 5`）。
    - **`I Am the Music Man`**（`4beb1230-41e1-4219-b1c6-6dd104ae5110`）：
      - `L05 'I play piano'` 静音底噪误焊（`16.72–16.91s`）彻底消除，干净还原为 **`5 (16.86–17.18s) · 4 · 3 (1拍) · 1 - (2拍)`**。
- **交付链路**：
  - Git Commits：`a7e6719`、`2056d65`（已推送至 `origin/main`）；
  - CT 107 Docker 栈已拉取重建部署并完成双曲热重算，`rameau-api`（`:9517`, healthy）与 `rameau-worker` 运行正常。
