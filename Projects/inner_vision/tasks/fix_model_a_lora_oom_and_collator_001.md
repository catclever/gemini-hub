---
id: fix_model_a_lora_oom_and_collator_001
title: 修复 training.py 四处 OOM 与 -100 标签覆盖缺陷并训通 Qwen3-8B Model A LoRA
status: backlog
priority: high
tags:
- scheme-b
- oom-fix
- lora
session: null
---

# 修复 training.py 四处 OOM 与 -100 标签覆盖缺陷并训通 Qwen3-8B Model A LoRA

## 任务目标与背景
修复 `training/lora_engine/training.py` 与 `training/train.sh` 中的 4 处阻塞级缺陷，并在目标 GPU 环境跑通 `Qwen3-8B` Model A LoRA 训练闭环：

1. **修复 24GB OOM（L460-471）**：取消无约束 `prepare_model_for_kbit_training` 对 `151,936 × 4096` `lm_head` 的全精度 `fp32` 转换与未分块 `2048 × 151,936` CE logits/grads 峰值膨胀（改为 `bf16` / chunked CE loss 或 Liger/CutCrossEntropy）。
2. **修复梯度检查点配置**：显式配置 `model.config.use_cache = False`、`model.enable_input_require_grads()` 与 `gradient_checkpointing_kwargs={"use_reentrant": False}`。
3. **修复 `-100` 标签覆盖（L663-669）**：将 `DataCollatorForLanguageModeling(self.tokenizer, mlm=False)` 替换为保留 `PackedStreamingJsonlDataset` `-100` prompt 掩码的 `default_data_collator` / 自定义 label-preserving collator。
4. **调整 `lora_alpha / lora_rank` 配比（L206-208）**：修正 `rank=64, alpha=16` 的偏小缩放比例并校准 `train.sh` 的 `max_seq_length` 显存基线，验证 `loss` 稳定下降且仅在监督区段生效。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
