---
id: basic_pitch_onnx_polyphonic_instrumental_track_026
title: 引入 Basic Pitch ONNX 伴奏复调多音识别与双轨主旋律图层
status: completed
priority: medium
tags:
- backend
- basic-pitch
- polyphonic
- onnx
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 引入 Basic Pitch ONNX 伴奏复调多音识别与双轨主旋律图层

## 任务目标与背景
Phase B 伴奏复调扒谱与双轨旋律（接续 Phase A）：基于 Spotify 轻量 Basic Pitch ONNX（~20MB，走 onnxruntime CPU、关闭 arena、零 PyTorch，适配现有 engines/basic_pitch_ext.py）对已分离的 instrumental.wav 提取完整复调多音音符（instrumental_notes.json，含最高声部 Skyline 主旋律 + 复调和声/低音音符，并可导出标准多轨 MIDI）；在前端谱面增加独立「伴奏旋律」图层开关（琥珀色区分人声铜绿），同时保留完整复调音符数据供后续钢琴卷帘/五线谱/GP8 导出使用。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（PVE `Antigravity` dev 引擎 + CT 107 端到端实测）**：
  - 440 Hz (A4 = MIDI 69) 正弦波张量实测校验 `basic_pitch_nmp.onnx`（226 KB），确认为按输出名映射：`StatefulPartitionedCall:2` = onset、`StatefulPartitionedCall:1` = note、`StatefulPartitionedCall:0` = contour，`MIDI = bin + 21`；已沉淀至 `kb/basic_pitch_onnx_pve_setup.md`。
  - 后端代码检查与单测（由 PVE dev 引擎执行，复用单次运行结果）：`uv run ruff check src tests` 通过，`uv run pytest` 全量通过（含新增 `backend/tests/test_basic_pitch_and_dual_track.py`，覆盖 ONNX 按名映射与 ORT 内存选项、440 Hz 实模冒烟、`extract_skyline_melody`、`extract_instrumental_melody` worker 任务、`POST /extract-instrumental` 及 `/sheet` 双轨首调移调不变性）。
  - 前端类型检查与构建：`npx tsc --noEmit && npm run build` 通过（`1643 modules transformed`，产物 412.78 kB JS / 51.09 kB CSS）。
  - CT 107 真实曲目端到端实测（`I Am the Music Man`, `4beb1230-41e1-4219-b1c6-6dd104ae5110`）：
    - `POST /api/v1/songs/{id}/extract-instrumental` 入队并由 `rameau-worker` 在 **`3.06s`** 内完成 2m37s 伴奏复调转录；
    - 持久化 `instrumental_notes.json` 含 **`2856` 复调音符**与 **`592` Skyline 主旋律音符**，前奏 4 小节（`0.46–8.32s`）成功输出 `32` 个伴奏简谱音符；
    - 移调验证：`?semitone_shift=2` 切至 `D Major` 时首调简谱数字严格不变（`same_movable_do=True`）；
    - 运行后容器常驻内存：`rameau-api 53.97 MiB / 512 MiB`、`rameau-worker 102.4 MiB / 2 GiB`，无 ORT 内存池泄漏。
- **交付链路**：
  - Git Commit：`ba2ff8d`（已推送至 `origin/main`）；
  - 模型权重：`basic_pitch_nmp.onnx`（SHA256 `2c3c1d14...0ec`）已同步至 CT 107 `/opt/stacks/rameau/models/`；
  - 生产部署：CT 107 `/opt/stacks/rameau` 已完成 `git pull && docker compose up -d --build`，`rameau-api`（`:9517`，healthy）与 `rameau-worker` 运行正常。
