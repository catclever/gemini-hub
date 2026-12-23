---
id: crepe_onnx_pitch_tracking_009
title: T3：轻量 CREPE ONNX 音高追踪引擎（附 pyin 兜底）
status: completed
priority: high
tags:
- mvp
- crepe
- onnx
- t3
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# T3：轻量 CREPE ONNX 音高追踪引擎（附 pyin 兜底）

## 任务目标与背景
T3 轻量音高追踪独立能力（4GB PVE LXC 友好，零 TensorFlow/PyTorch）：
- backend/pyproject.toml [audio] 新增 onnxruntime（自动探测 OpenVINOExecutionProvider 并回退 CPUExecutionProvider）
- 实现 engines/crepe_pitch.py（CrepePitchTracker）：支持 ONNX Runtime CREPE-tiny/full 推理（16kHz 分帧归一化 + 360-bin 局部加权解码 + 置信度过滤），并内置 librosa.pyin 零权重优雅兜底；支持读写标准 .npy 结构化音高曲线（times_sec / f0_hz / confidence）
- 暴露独立探测/提取测试，验证已知频率正弦/滑音/旋律 f0 误差 < 20 cents
参考知识库：kb/architecture_and_topology.md、kb/pve_audio_stack_and_chordino.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 拉取 `crepe-tiny.onnx`（1.9 MiB，`frames (N, 1024)` → `salience (N, 360)`）并安装 `onnxruntime==1.32.0`。
   - PVE 单元测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest tests/test_crepe_pitch.py -v` → **`7 passed in 5.96s`**（覆盖 `hz_to_midi`/`midi_to_note_name`、`.npy` 读写、`pyin` 兜底与真实 `crepe-tiny.onnx` 4 音阶旋律实测，误差均 < 20 cents 且静音段归零、零 LXC `pthread_setaffinity_np` 报错）。
   - 修复 5 处 ruff 提示（`RUF046` + `BLE001`）。
2. **交付与环境流向**：
   - T3 已合入 `config.py`、`.env.example`、`engines/crepe_pitch.py`、`tests/test_crepe_pitch.py`，将在 T4 完成后随整批清唱定调能力一并提交推送 `catclever/Rameau`。
   - 知识库已沉淀 `kb/crepe_onnx_pve_setup.md`。
