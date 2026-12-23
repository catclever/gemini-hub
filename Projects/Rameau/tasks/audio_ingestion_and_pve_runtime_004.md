---
id: audio_ingestion_and_pve_runtime_004
title: T1：PVE Python 3.11 音频底座与上传/拉取入库
status: completed
priority: high
tags:
- mvp
- audio
- t1
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# T1：PVE Python 3.11 音频底座与上传/拉取入库

## 任务目标与背景
T1 音频底座与入库链路：
- 在 PVE 安装 ffmpeg 并通过 uv 准备 Python 3.11 环境，验证 chord-extractor (Chordino) 在 Debian trixie 上可安装运行
- 配置 backend/.python-version (3.11) 与 pyproject.toml ([audio] 可选依赖组 + python-multipart)
- 实现 services/audio_io.py（ffmpeg 标准化单声道 WAV、音频探针、yt-dlp 在线链接拉取）
- 新增 POST /api/v1/songs/upload（本地音频上传落盘并入队 analyze_audio）及单元测试
参考知识库：kb/architecture_and_topology.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 系统与 Python 3.11 环境：`ffmpeg 7.1.6`、`build-essential`、`Python 3.11.16` 就绪；`uv sync --extra audio` 成功编译 `vamp==1.1.0` 并安装 58 个依赖包，合成 C 大三和弦首跑 `Chordino().extract()` 返回 `ChordChange(chord='C', timestamp=0.464)`。
   - PVE 单元测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v` → **`18 passed, 2 warnings in 0.92s`**（含 9 个新增 `test_audio_io_and_upload.py` 测试）。
   - 代码风格：`ruff check` 仅 1 处 `RUF019`（`audio_io.py:198` `dict.get`），已即刻修复。
2. **交付与环境流向**：
   - T1 草稿已通过 `merger` 合入 `backend/src/rameau/services/audio_io.py`、`songs.py`、`main.py`、`pyproject.toml`、`tests/test_audio_io_and_upload.py`，已同步 PVE（将随 T2 一并提交推送 `catclever/Rameau`）。
   - 知识库已记录 `kb/pve_audio_stack_and_chordino.md`。
