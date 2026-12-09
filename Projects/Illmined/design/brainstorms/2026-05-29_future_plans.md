---
date: 2026-05-29
migrated_at: 2026-11-11
status: brainstorm
title: 未来探索计划与产品化 Demo 路线备忘
---

# 未来探索计划与产品化 Demo 路线备忘

*(迁移归档自工作区旧版 `.agent/future_plans.md` 与平台部署路线调研)*

## 1. 非统一内存架构下的动态重载 (VRAM Swapping — 面向未来独立显卡架构)
- **概念**：在 `x86 CPU + NVIDIA 独立显卡` 物理隔离架构上，将全量权重（如 15GB）驻留主机 RAM，GPU VRAM 仅保留最活跃的 40% 神经元权重；当语境切换时经 PCIe 总线按需换入换出。
- **当前状态**：Apple Silicon UMA 下无物理隔离收益，暂缓；留作独立 GPU 平台扩展方向。

## 2. 基于聚类的粗粒度动态 MoE (Mac 版平民 MoE)
- **概念**：离线将稠密 MLP 聚类划分为若干大专家块，推理时以序列级轻量路由直接调用对应专家子模块，规避逐 Token 掩码开销。
- **进展更新**：已在 `clustered_moe/` 中完成初版原型（`neuron_clustering.py` + `MacMoE`）。

## 3. 极度量化与高精度的身份对调 (Precision Swapping — 面向超快 NVMe 服务器)
- **概念**：活跃区 40% 保持 FP16，休眠区 60% 压缩至 INT2/1-bit，原版 FP16 置于高速 NVMe SSD 按需流式反量化。
- **当前状态**：本地单机 UMA 暂缓。

## 4. 平台化展示 Demo 路线备选
- **路线 A（最推荐）**：基于 `Gradio` / `Streamlit` 构建本地极简 Web UI（含层间稀疏率滑块与实时神经元动态休眠赛博热力图），Mac 用户 `uv run app.py` 即开即玩。
- **路线 B**：移植 PyTorch 版本部署至 Hugging Face Spaces（仅能做算法演示，丧失 UMA 带宽跳过红利）。
