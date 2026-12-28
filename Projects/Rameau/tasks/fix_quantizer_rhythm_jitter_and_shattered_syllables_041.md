---
id: fix_quantizer_rhythm_jitter_and_shattered_syllables_041
title: 修复简谱节奏边界抖动与短滑音音节漏检
status: completed
priority: medium
tags:
- backend
- quantizer
- jianpu
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 修复简谱节奏边界抖动与短滑音音节漏检

## 任务目标与背景
修复人声量化器两处精准问题（严格控制零副作用）：
1. 在 `_coalesce_shattered_short_syllables` 中，对原本都会被最短音长门槛丢弃的连续极短音高碎片（单段 `< effective_min_note_sec`、间隔 `<= 0.02s`、跨度 `<= 1.65st`、合并总长 `<= 0.16s`、高置信度 `>= 0.72`、高能量 `>= 0.35*p90`、无双 onset 分隔）进行合并，救回被滑音/10ms 微断拆碎的真实唱词音节（如 *Zoom Zoom Zoom* 的 `So`、`step`）；
2. 在 `_quantize_note_grid` 中针对 16 分音符网格的边界抖动，为 `[0.25b, 0.50b)` 且紧跟短辅音停顿（`<= min(0.12s, 0.30*beat_sec)`）的音符计入辅音起音间隔（上限严控 `0.50b`），并避免相邻八分音符因反向网格舍入被压回十六分音符，使相同节奏乐句保持稳定一致。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **代码与单测（PVE Antigravity）**：
  - `uv run ruff check src tests`：`All checks passed!`（0 errors）
  - `uv run pytest -q`：**127 passed**（含新增单测 `test_quantizer_stabilizes_8th_note_rhythm_and_rescues_shattered_syllable`，验证平行乐句八分音符一致性、真实 16 分音符不被误升以及 `0.11s` 微断滑音音节救回）
- **交付轨迹**：
  - Commit `ae04ffa` 已推送 `origin/main`（`b994880..ae04ffa`）
  - CT 107 (`/opt/stacks/rameau`) 已 `git pull --ff-only origin main && docker compose up -d --build rameau-api rameau-worker`，`rameau-api` Healthy、`rameau-worker` Started
- **真实曲目实测（CT 107 `POST /api/v1/songs/{id}/requantize`）**：
  - *Zoom Zoom Zoom*（`165 -> 172 notes`）：
    - `L02 We're going to the moon`：`6= 5_ 4_ 3= 2= 1` → **`6_ 5_ 4_ 3_ 2_ 1`**
    - `L04 We'll be there very soon`：`6= 5= 4= 3_ 2_ 7,` → **`6_ 5_ 4_ 3_ 2_ 7,`**（两句平行乐句节奏完全一致）
    - `L05 So if you'd like to take a trip`：`6= 6_ 6= 4= 5= 5= 5=` → **`2_ 6= 6_ 6= 4_ 5= 5= 5=`**（救回句首 `So`）
    - `L06 Just step inside my rocket ship`：`3= 2_ 1_ 5= 5= 5=` → **`4= 3_ 2_ 1_ 5_ 5_ 5=`**（救回 `step (4)`）
  - *I Am the Music Man*（`317 -> 321 notes`）：`L01`（`5_ 5_ 3_ 3_ 3_. 5.`）、`L03`（`5_ 5_ 5_ 6_ 5.`）、`L05`（`5= 5_ 4= 3 1 -`，顺带救回句首 `I`）等全部正向改善、无副作用回退。
