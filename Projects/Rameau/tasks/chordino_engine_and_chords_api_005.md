---
id: chordino_engine_and_chords_api_005
title: T2：Chordino 和弦识别、原曲定调与移调查询接口
status: completed
priority: high
tags:
- mvp
- chordino
- t2
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# T2：Chordino 和弦识别、原曲定调与移调查询接口

## 任务目标与背景
T2 歌曲→和弦与原曲定调闭环（依赖 T1）：
- 实现 engines/chordino.py（主引擎 chord-extractor/NNLS-Chroma，自动配置 VAMP_PATH，附 librosa 色度兜底）
- 实现 engines/key_align.py 原曲调性推断（和弦序列 + Krumhansl-Schmuckler）与等音拼写和弦移调工具
- 接入 worker.py analyze_audio 完整流水线（拉取/标准化 -> 和弦提取 -> 落盘 chords.json 并写入 assets -> 更新 songs.original_key 与 ready 状态）
- 新增 GET /api/v1/songs/{song_id}/chords?semitone_shift=N 接口
- 在 PVE 上完成单测与真实音频验证
参考知识库：kb/architecture_and_topology.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE Python 3.11.16 全量测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v` → **`26 passed, 5 warnings in 5.01s`**，包含真实端到端测试 `test_end_to_end_upload_worker_chordino_and_chords_api`（上传 8s 合成泛音 `C-Am-F-G` WAV → `ffmpeg` 标准化 → 真实 `Chordino` 提取和弦 → Krumhansl-Schmuckler 识别 `C Major` → `/api/v1/songs/{id}/chords?semitone_shift=2` 移调至 `D Major` + `D-Bm-G-A` 与 2 升号调号）。
   - 代码静态检查：`/root/.local/bin/uv run ruff check src tests` → **`All checks passed!`（0 errors）**。
2. **交付与环境流向**：
   - Commit SHA：`52c80a4`（已从 PVE 推送至 `origin/main` -> `https://github.com/catclever/Rameau`），Mutagen 双向同步已 flush。
   - 待公主使用真实歌曲端到端实测验收后标记 `completed` 并继续推进 T3/T4（清唱定调）。
