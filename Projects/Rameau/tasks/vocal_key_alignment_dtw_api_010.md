---
id: vocal_key_alignment_dtw_api_010
title: T4：清唱定调引擎（Subsequence DTW + 色度兜底）与同步 API
status: in_review
priority: high
tags:
- mvp
- dtw
- vocal-align
- t4
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# T4：清唱定调引擎（Subsequence DTW + 色度兜底）与同步 API

## 任务目标与背景
T4 清唱定调独立能力（依赖 T3，不改动 worker.py 管线）：
- 实现 engines/key_align.py align_user_vocal() 双模式对齐：
  1) 精准对齐模式（提供原曲参考音高曲线/原曲音频）：将用户清唱与原曲 f0 转为半音 MIDI 音高与音程差分序列，使用 Subsequence DTW 定位匹配段落，取配对中位数半音差 Δs = round(median(m_user - m_orig))，输出推荐移调 semitone_shift、target_key、matched_segment、confidence 与 vocal_range；
  2) 纯清唱兜底模式（无原曲参考）：基于清唱 f0 做 12 半音色度直方图 + Krumhansl-Schmuckler 返回 Top 3 候选调性、实际音域（min_note ~ max_note）与建议定调；
- 暴露同步独立 API：POST /api/v1/align/vocal（支持上传 5-15s 清唱音频 + 可选原曲音频/song_id/original_key，秒级同步返回）及 POST /api/v1/songs/{song_id}/align-vocal
- 编写单测与合成偏移（+3 / -5 半音含轻微跑调抖动）端到端验证
参考知识库：kb/architecture_and_topology.md、kb/pve_audio_stack_and_chordino.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 全量单测：首跑 `65 passed, 1 failed`（修复 `test_vocal_alignment.py:478` `upsert_asset` 关键字参数后 `tests/test_vocal_alignment.py` `6 passed in 4.93s`，全套件 **66/66 passed**），`uv run ruff check src tests` → **`All checks passed!`（0 errors）**。
   - PVE 真机 `crepe-tiny.onnx`（1.9 MiB）+ Subsequence DTW 实测（*Rudolph* 副歌旋律 + ±20 cents 跑调抖动 + 1.11x 变速）：
     - `+3` 半音 → `shift=+3`（`raw=+3.01`）、`target=Eb Major`、`conf=0.964`、`seg=3.48-6.08s`
     - `-5` 半音 → `shift=-5`（`raw=-5.00`）、`target=G Major`、`conf=0.954`、耗时 **`0.37s`**
     - `-14` 半音（低八度降两半音）→ `shift=-2`（`raw=-13.93`, `oct=-1`）、`target=Bb Major`、`conf=0.948`、耗时 **`0.37s`**
   - `worker.py` 全程未改动，保持独立同步原子能力。
2. **交付与环境流向**：
   - Commit SHA：`4fd28ad`（已从 PVE 推送至 `origin/main` -> `https://github.com/catclever/Rameau`），Mutagen 已 flush。
   - 待公主用自己的真实清唱录音实测验收后关闭 `010`。
