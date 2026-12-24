---
id: onnx_vocal_separator_011
title: T5：轻量 ONNX 人声分离引擎（UVR-MDX-NET）
status: completed
priority: high
tags:
- onnx
- vocal-sep
- mdx-net
- t5
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# T5：轻量 ONNX 人声分离引擎（UVR-MDX-NET）

## 任务目标与背景
T5 轻量级 ONNX 人声/伴奏分离独立能力（4GB PVE LXC 友好，复用 onnxruntime）：
- 在 PVE 拉取验证轻量化 UVR-MDX-NET ONNX 模型（~30-65 MB，纯 CPU 内存 < 400 MB，零 PyTorch）
- 实现 engines/vocal_sep.py（ONNX Runtime STFT/ISTFT 分块推理，支持显式 LXC 线程数、提取 vocals.wav 与 instrumental.wav，不耦合 worker.py）
- 暴露独立同步/测试能力并验证在真实歌曲 Rudolph 上的人声剥离效果与耗时
参考知识库：kb/architecture_and_topology.md、kb/crepe_onnx_pve_setup.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 拉取 `Kim_Vocal_2.onnx`（64 MiB，`['batch_size', 4, 3072, 256]`），单分块（~6s 立体声）纯 CPU 耗时 **`4.94s`**（零 PyTorch）。
   - PVE 单元测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest tests/test_vocal_sep.py -v && /root/.local/bin/uv run ruff check src tests` → **`6 passed in 9.35s`**，**`All checks passed!`（0 errors）**（含 STFT/ISTFT 内部重构误差 `< 1e-4`、双分块无缝拼接与真实 `Kim_Vocal_2.onnx` 5 秒集成测试）。
2. **交付与环境流向**：
   - T5 已合入 `config.py`、`.env.example`、`engines/vocal_sep.py`、`tests/test_vocal_sep.py`，将随 T6 一并提交推送 `catclever/Rameau`。
   - 知识库已沉淀 `kb/mdx_vocal_sep_pve_setup.md`。
