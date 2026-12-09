---
id: harden_arcana_multibackend_foundation_020
title: 夯实 arcana 多后端白盒推理基建（MLX + PyTorch + torch.Tensor 透传 + 独立单测）
status: completed
priority: high
tags:
- arcana
- infra
- pytorch
- mlx
- testing
session: conversation://bf21ef40-17c6-4dad-a689-79fef4f76a14
---

# 夯实 arcana 多后端白盒推理基建（MLX + PyTorch + torch.Tensor 透传 + 独立单测）

## 任务目标与背景
夯实 arcana/ 白盒多后端基建：抽离 arcana/backends/（MLXBackend、TorchBackend、MockBackend），打通 tensor_to_numpy/numpy_to_reference_tensor 对 torch.Tensor(CUDA/MPS/CPU, bf16/fp16/fp32) 的无损透传，放开模型家族注册表，将 astrolabe/flux.py 层发现与 4-bit 校验上收至 arcana/conduit.py，统一 arcana/metrics.py 后端无关 generate_with_hooks 与 compute_wmt21_ppl，并补齐独立 arcana/tests/ 契约单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 多后端白盒能力与 DAG 纯净度验证 (Multi-Backend & Purity Verification)
- **全量单测**：`cd /Users/kael/workbench/magician && .venv/bin/pytest -q`（Exit Code: `0`）——共收集 `146` 项测试，**`143 passed, 3 skipped in 17.46s`**（包含新增 `arcana/tests/test_conduit_backends.py` 7 项离线 PyTorch/MLX 契约测试：零顶层 `torch`/`mlx` 导入、`TorchBackend` 自动识别与原生 `register_forward_hook`、tuple 保留、`torch.bfloat16` 透传无损往返、`TorchBackend` vs `MockBackend` `< 1e-5` 数值对齐、4-bit 全方位拦截、开放式模型家族注册；3 个 skipped 为无 Metal GPU 沙箱内的 Metal 硬件测试）。
- **零 RuntimeWarning CLI 自检**（`-W error::RuntimeWarning`）：`astrolabe.forge --dry-run-smoke`、`astrolabe.orrery.conjunction --help`、`astrolabe.orrery.zenith --help`、`astrolabe.orrery.rehearsal --help`、`astrolabe.orbits.runner --help` 全部 exit `0`、零警告。
- **单向依赖 DAG 与遗留属性清理检查**：
  - `grep -rn "from astrolabe\.\|import astrolabe\.\|from goblins\.\|import goblins\." arcana` → `0` matches（`DAG_CLEAN`）
  - `grep -rn "_alchemy_hook\|_alchemy_orig" arcana astrolabe` → `0` matches（`ALCHEMY_CLEAN`）

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **Git 提交**：`main` 分支提交 `b62588b`（`feat(arcana): add pluggable PyTorch/MLX white-box backends, torch.Tensor passthrough, and arcana test suite`，16 files changed；工作区内另有一项并行任务 `#018` 的 `alidade` 未提交文件已刻意隔离未混入本次提交）。
- **知识库同步**：已更新 `kb/magician_arcane_architecture_charter.md` 与 `kb/playbook.md`。
