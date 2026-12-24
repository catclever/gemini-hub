---
id: backend_pipeline_and_workbench_api_016
title: 后端极速入库管线、按需人声简谱任务与工作台补齐接口
status: completed
priority: high
tags:
- backend
- worker
- pipeline
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 后端极速入库管线、按需人声简谱任务与工作台补齐接口

## 任务目标与背景
Phase 1 of Rameau Web Workbench & Pipeline (parent: frontend_web_workbench_and_pipeline_015).

完成后端 worker.py 全链路与工作台补齐接口：
1. `handle_analyze_audio` 默认走极速模式：支持 `lx://<source>/<song_id>` 实时拉取音频+缓存 `lyrics_lrc`（不缓存签名 URL），接 `normalize_to_wav -> Chordino -> KeyAligner -> chords.json`，可选 `extract_vocals=True` 串行执行人声/简谱。
2. 新增按需异步任务 `extract_vocals_and_melody` 及 `POST /api/v1/songs/{id}/extract-vocals`（防重复入队；任务失败不覆盖已 `ready` 歌曲状态）：运行 `Kim_Vocal_2.onnx`（`stem_vocals`/`stem_instrumental`）→ `crepe-tiny.onnx`（`vocal_pitch_npy`）→ `segment_pitch_contour`（`melody_notes_json`），严格保持 ONNX 显式线程参数。
3. 补齐工作台 API：`GET /songs/{id}/sheet` 自动加载 `melody_notes_json` 并支持 `source_type="chordpro"` 渲染；新增 `GET /songs/{id}/stems/{stem}`（mix/vocals/instrumental，Range 支持）、`PUT /songs/{id}/lyrics`、`DELETE /songs/{id}`；FastAPI 支持生产期同端口托管 `frontend/dist` SPA（不吞 `/api/*` 404）。
4. 补充完整单测并通过 PVE `uv run pytest` 与 `ruff check src tests`。

参考 KB：`kb/architecture_and_topology.md`、`kb/pve_ct107_music_services.md`、`kb/crepe_onnx_pve_setup.md`、`kb/mdx_vocal_sep_pve_setup.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：PVE `cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest` **97 passed, 0 failed**（含新增 712 行 `test_worker_pipeline_and_workbench_api.py`）；`/root/.local/bin/uv run ruff check src tests` **All checks passed (0 errors)**。
- **交付与环境流向**：PVE `main` Commit `93e4193`（8 files changed, +1499/-11），已通过 Mutagen 同步至 Mac 工作区。
