---
id: fix_phase0_v3_amp_fp16_overflow_and_bf16_auto_062
title: 修复 Phase 0 v3 AMP FP16 半精度溢出并启用 L4/A100 自动 BF16 混合精度
status: completed
priority: high
tags:
- phase0-v3
- amp
- fp16
- bf16
- hotfix
session: ce5e032f-64e2-4311-974a-55cddb715c0d
---

# 修复 Phase 0 v3 AMP FP16 半精度溢出并启用 L4/A100 自动 BF16 混合精度

## 任务目标与背景
修复 Phase 0 v3 在 CUDA `torch.autocast` (FP16 `c10::Half` 范围 `±65504`) 下的 `s_masked.fill_diagonal_(-1e9)` 溢出报错，并全面加固 `god_manifold_loss.py` 与 `project_to_sphere` 的相似度矩阵、1024x1024 协方差白化与 `logsumexp` 统一使用 FP32 精确运算，同时为 `train_phase0_v3_cuda.py` 增加 Ampere/Ada (L4/A100) 自动 `bf16` / T4 自动 `fp16` 混合精度自适应调度。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 修复内容摘要
1. **彻底消除 CUDA AMP `c10::Half` (`float16`) 溢出与下溢隐患**：
   - `training/losses/god_manifold_loss.py`：将 `compute_cloud_and_mixup_loss` 与 `evaluate_god_manifold_health` 中的 `s_masked.fill_diagonal_(-1e9)` 全面替换为 `.float().clone()` + `fill_diagonal_(float("-inf"))`；为 `compute_teacher_consensus_matrix`、`compute_centered_cosine_matrix`、`compute_vicreg_and_uniformity_loss`（`1024x1024` 协方差 Frobenius 累加与球面 `logsumexp`）、InfoNCE logits 及 `_compute_participation_ratio` 显式包裹 `torch.autocast(device_type=..., enabled=False)` 并强制 `float32` 归约。
   - `model/god_encoder_cuda.py` & `model/adapter_cuda.py`：`project_to_sphere` 与 `sample_dirichlet_weights` 单纯形归一化强制在 `float32`（`autocast(enabled=False)`）下完成再转回目标 `dtype`，并将无参 `torch.is_autocast_enabled()` 修正为设备感知的 `torch.is_autocast_enabled(x.device.type)`；同时规避了 PyTorch 2.10 Apple MPS 在冻结输入下 `native_layer_norm_backward` 未初始化显存垃圾值的底层算子缺陷。
2. **自适应混合精度开关 (`--mixed_precision`)**：
   - `training/train_phase0_v3_cuda.py` 新增 `--mixed_precision`（`choices=["auto", "bf16", "fp16", "fp32"]`, 默认 `"auto"`）：在支持 `bf16` 的 Ampere/Ada/Hopper GPU（Colab L4 / A100）自动启用零溢出的 `torch.bfloat16`（关闭 `GradScaler`），在 T4 等卡自动回退至安全的 `torch.float16 + GradScaler`。

## 验证结论
1. **质量验证（Quality Verification）**：
   - 字节码编译检查：`.venv/bin/python3 -m py_compile model/adapter_cuda.py model/god_encoder_cuda.py training/losses/god_manifold_loss.py training/train_phase0_v3_cuda.py dev_tests/test_phase0_v3_god_manifold.py` -> **Exit Code 0**。
   - 全量流形与 AMP 溢出回归单测：`.venv/bin/python3 dev_tests/test_phase0_v3_god_manifold.py` -> **Exit Code 0**（`Test 5` 在 `z_dim=1024` 纯 `c10::Half` 下 `loss=16.7164`、`bfloat16` `autocast` 下 `loss=18.9981`，梯度与健康度全量有限；`Test 2` 240 步收敛 `PR=154.8 > 150`、`ReconCos=0.920 > 0.90`、`RelSpearman=0.914`、`MidpointCos=0.952`；`Test 3` Safetensors 导出重载 `max_diff=0.00e+00`）。
2. **交付链路追溯（Delivery Trace）**：
   - 本地 Commit SHA：`bb8e8ba` (`fix(phase0): fix AMP float16 overflow in god_manifold_loss and auto-enable bf16 (#062)`)。

- 远端推送状态：`git push origin main` -> **`97b5175..bb8e8ba main -> main`** 已同步至 `github.com/catclever/HollyShit.git`。
