---
title: 方案 B：Model A LoRA 显存与掩码修复及远期对接 Cartridge 路线图
description: 记录 inner_vision Model A Qwen3-8B LoRA 训练脚本的四处源码级 bug（24GB OOM、use_cache/input_require_grads、DataCollator
  覆盖 -100 标签、alpha/r 配比）及先修好自身再远期对接 Cartridge 的路线图。
date: '2026-11-27'
---

# 方案 B：Model A LoRA 显存与掩码修复及远期对接 Cartridge 路线图

## 1. 当前战略定位（独立先行，双端就绪后再合流）
- **先独立修好 `inner_vision` 本身的 `Model A`（客观物理世界演化引擎）**：在 `Qwen3-8B` 上先让 `build_atom_construction_dataset.rb` + `training/lora_engine/training.py` 训通并达到稳定的物理一致性与算子执行率。
- **远期耦合形态（暂不提前硬接）**：待 `inner_vision`（Model A）与 `Cartridge`（Scheme A 活体书魂）各自跑顺后，再让 `Model A` 吐出客观物理原子流，交由 `Cartridge` 担任 `Model B`（主观叙事与灵魂过滤层）执行非线性视觉/情绪重写。

## 2. `training/lora_engine/training.py` & `train.sh` 源码级缺陷清单（必须优先修复）
代码审计确认以下 4 处缺陷直接导致 24GB GPU OOM 与监督信号失效：

### Bug 1：24GB OOM 根因 —— `lm_head` 全精度放大 + 未分块 Cross-Entropy（第 460-471 行）
- 现状代码：
  ```python
  if self.model_args.use_4bit or self.model_args.use_8bit:
      model = prepare_model_for_kbit_training(model)
  ```
- 机理：`prepare_model_for_kbit_training(model)` 在 `Qwen3-8B` 词表 `151,936 × 4096` 下将 `lm_head` 强制 upcast 为 `fp32`（约 `2.5 GB`），再叠加 `max_seq_length=2048` 下未分块的 `2048 × 151,936` `fp32` Cross-Entropy logits 与梯度（峰值再增约 `4.5 GB`），在 24GB 显存卡上必然 OOM。
- 修复方案：改用 `use_gradient_checkpointing="unsloth"` 或定制轻量 k-bit 准备逻辑（保留 `lm_head` 为 `bf16` / chunked CE loss），或使用 Liger Kernel / `CutCrossEntropy` 对 `2048 × 151,936` 做分块 loss。

### Bug 2：缺失梯度检查点配套开关与 `use_cache` 关闭（第 460-471 行邻接配置）
- 现状：未显式设置 `model.config.use_cache = False`，未调用 `model.enable_input_require_grads()`，也未给梯度检查点传入 `gradient_checkpointing_kwargs={"use_reentrant": False}`，存在反传断链与冗余 KV cache 显存占用风险。

### Bug 3：DataCollator 静默覆盖 `-100` Prompt Mask（第 663-669 行）
- 现状代码：
  ```python
  trainer = Trainer(
      model=self.model, args=self.training_args,
      train_dataset=train_dataset, tokenizer=self.tokenizer,
      data_collator=DataCollatorForLanguageModeling(self.tokenizer, mlm=False),
  )
  ```
- 机理：`PackedStreamingJsonlDataset` 已经精心生成了带 `-100` prompt 掩码的 `labels`，但 `DataCollatorForLanguageModeling(..., mlm=False)` 会在 collate 阶段用 `input_ids` 直接覆写全部 `labels`（仅将 pad 置 `-100`），导致训练时连同输入 prompt 一起计算 loss，梯度被长文本上下文稀释。
- 修复方案：替换为 `default_data_collator`（或保留既有 `labels` 字段的自定 padding collator）。

### Bug 4：`LoRA` 超参配比失衡（第 206-208 行）与 `train.sh` 长度压力
- 现状代码：`lora_rank: int = field(default=64, ...)`，`lora_alpha: int = field(default=16, ...)`（alpha/rank = 0.25 偏小，放大了低秩矩阵更新所需的步长与方差），且 `train.sh` 默认 `max_seq_length 2048` + `packing True`。
- 修复建议：结合显存预算收敛至 `r=16~32, alpha=32~64`（确保 `alpha >= r` 或启用 `rsLoRA`），并将 `max_seq_length` 与单卡显存实测对齐后再开启完整打包训练。

## 3. 算子数据缺口与远期双端桥接计划
- `tools/build_atom_construction_dataset.rb` 当前已覆盖静态构建算子 `<|A_SKELETON|>`、`<|A_EXPAND|>`、`<|A_INFILL|>`。
- 待 LoRA 训通后，下一步需补全物理动态演化算子 `<|A_INJECT|>`（因果反应）与 `<|A_AUDIT|>`（一致性检定），再行对接 Cartridge `Model B` 接口。
