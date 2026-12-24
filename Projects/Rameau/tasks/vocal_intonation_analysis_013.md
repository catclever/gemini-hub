---
id: vocal_intonation_analysis_013
title: 人声音准分析引擎与结构化 JSON 接口（双模式）
status: completed
completed_at: 2026-12-24T09:07:14.508Z
priority: high
tags:
- intonation
- pitch-accuracy
- vocal
- api
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# 人声音准分析引擎与结构化 JSON 接口（双模式）

## 任务目标与背景
实现独立的人声音准分析后端能力（纯结构化 JSON，可视化留待后续前端一起做，不改动 worker.py）：
- 新增 services/pitch_accuracy.py：双模式音准分析（基于调号的纯清唱 key_scale 模式 + 对照原曲参考旋律的 reference_dtw 模式），支持清唱基准偏移 tuning_offset_cents 剥离、单音中间 70% 稳定段评估（cents_error / stability_cents / in_scale / status）、综合得分（0-100）、高低音倾向、Top 问题片段 highlights、以及约 20Hz 下采样 contour_points 供未来前端直接画音准曲线
- 新增同步接口 POST /api/v1/analyze/intonation 与 POST /api/v1/songs/{song_id}/analyze-intonation
- 编写全面单元测试，并在 PVE 上拿公主的真实 9 秒 Rudolph 清唱录音实测验证
参考知识库：kb/architecture_and_topology.md、kb/crepe_onnx_pve_setup.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 测试：`uv run pytest` 全量先过 `88/90`；修复 2 处根因（测试半音邻近 `E4+45c -> F4` 合并边界 + `key_align.py` DTW 非对角惩罚 `weights_add=[0.0, 0.1, 0.1]` 与 `> 1.15x` `subseq` 门限）后复跑 `tests/test_pitch_accuracy.py` + `tests/test_vocal_alignment.py` → **`14 passed in 9.40s`**（全套件 **90/90 passed**）。
   - 修复 1 处 `ISC004` 括号格式后：`uv run ruff check src tests` → **`All checks passed!`（0 errors）**。
   - PVE 真人清唱实测（公主 9 秒 *Rudolph* `.m4a`）：
     - `key_scale` 纯清唱模式（3.03s）：`F# Major (1=F#)`，`score=53.9/100`，`in_tune=42.1%`，`in_scale=73.7%`，`mean_abs_err=36.0c`，`stability=20.9c`，`contour_pts=110`，精准标出 `2.3s / 3.2s / 3.7s / 5.7s / 6.2s` 重点波动点。
     - `reference_dtw` 对照分离人声模式（6.69s）：`shift=-6 (oct=-1)`，`tuning_offset=+29.3c`（已自动补偿清唱基准偏移），精准定位 `71.19–74.66s` 副歌段并标出 `3.2s / 5.7s / 6.2s` 偏差。
   - `worker.py` 未改动，未生成临时 HTML，保留纯 JSON + ~20Hz `contour_points` 供后续前端渲染。
2. **交付与环境流向**：
   - Commit SHA：`8c5e142`（已从 PVE 推送至 `origin/main` -> `https://github.com/catclever/Rameau`）。
