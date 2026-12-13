---
id: optimize_phase5_v5_training_throughput_103
title: Phase 5 v5 纯 z_god 右脑训练热路径无损吞吐提速（BF16 速度场 / 拍扁批处理 / 异步预取）与无缝热重启
status: active
priority: high
tags:
- phase5
- v5
- optimization
- cuda
- bf16
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v5 纯 z_god 右脑训练热路径无损吞吐提速（BF16 速度场 / 拍扁批处理 / 异步预取）与无缝热重启

## 任务目标与背景
对 Phase 5 v5 纯 z_god 右脑 1.6M 训练热路径（`model/phase5_v5_pure_zgod_right_brain_cuda.py` 与 `training/train_phase5_v5_right_brain_cuda.py`）执行零权重破坏、100% `resume_phase5_v5_1p6m.pt` 无缝兼容的吞吐提速改造：(1) 细化 `_fp32_guard` 边界，放行 `vel_net` / `prior` 线性层走 CUDA BF16 Tensor Core，同时保持全部球面测地线算子（`exp_map`/`log_map`/`acos`/`normalize`）、InfoNCE 与 Mamba SSM 状态扫描严格在 FP32；(2) 消除 `Phase5V5RightBrain.compute_loss` 内重复 `predict_prior` 调用与每拍 `.item()` CPU-GPU 同步屏障，并将重负载 `micro_flow_head` / `macro_flow_head` / `knowledge_selector` / `stop_head` 拍扁为单次批矩阵计算；(3) 在训练器侧加入异步后台 CPU 预取队列与冻结 P1 v3 有效长度动态裁剪 + `chunk_size=512`；(4) 单测通过后推送 GitHub 并从最新云端 `resume_phase5_v5_1p6m.pt` 无缝热重启接续训练。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
