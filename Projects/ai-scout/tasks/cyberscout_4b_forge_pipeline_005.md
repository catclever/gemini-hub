---
id: cyberscout_4b_forge_pipeline_005
title: 构建 CyberScout-4B 靶场验真与 Colab Unsloth 炼丹管线
status: backlog
priority: medium
tags:
- phase4
- forge
- lora
- grpo
session: null
---

# 构建 CyberScout-4B 靶场验真与 Colab Unsloth 炼丹管线

## 任务目标与背景
在解耦的 forge/ 目录构建靶场语料自动验真器（校验引证原句与沙盒文件/日志一致性）与 Colab Unsloth 微调脚本：以 Qwen3-4B / Gemma 4 E4B 为基座执行 QLoRA SFT + 可验证奖励 GRPO，导出零云端 API 依赖的 .gguf (llama.cpp) 与 MLX 4-bit 专属斥候模型权重。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
