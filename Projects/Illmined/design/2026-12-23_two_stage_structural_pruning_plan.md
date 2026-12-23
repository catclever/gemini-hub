---
title: Illmined 二级火箭架构设计：MLX 原生三维渐进真剪枝 + 在线动态加速
date: '2026-12-23'
status: approved
milestone_1: 离线三维物理真剪枝 + 单层局部重构 + 4-bit 落盘 + 五维评测基座
milestone_2: 在线 4-bit 原地动态稀疏 (gather_qmm / SVDP) 或无损自投机解码
---

# Illmined 二级火箭架构设计（2026-12-23）

## 1. 背景与目标定位
- **硬件与环境**：Apple M2 Max（64 GB UMA，400 GB/s），Python 3.12（`uv`），`mlx>=0.31.2`，`mlx-lm>=0.31.3`。
- **本地可用基座模型（免下载）**：
  - 冒烟沙盒：`Qwen/Qwen3-1.7B`（3.80 GB，28 层，16Q / 8KV，`head_dim=128`，`inter=6144`，`tie_word_embeddings=True`）
  - 主力目标：`Qwen/Qwen3-8B`（15.27 GB，36 层，32Q / 8KV，`head_dim=128`，`inter=12288`，`tie_word_embeddings=False`）
- **核心目标**：突破旧路线“全量参数仍常驻内存、仅靠 Decode 跳块提速”的局限，转向**离线物理真剪枝（瘦身 25%–35% + 缩小 KV Cache + 直出原生 4-bit 模型）**作为一级火箭，将在线 4-bit 动态稀疏/自投机作为二级火箭（Milestone 2）。

## 2. 墓地反模式规避与知识库对齐
已通过 `kb_audit` 核查：
1. **规避反模式 2（Prefill 70% 零补偿直砍导致 ICL 失忆）**：将物理剪枝比例控制在 25%–35%，保护浅/中层语义与 ICL 核心层，通过 `Putri` 闭式岭回归补偿 + `Free-Lunch` 单层局部激活重构修复投影子空间，并以**多篇虚构知识盲测**作为硬性一票否决门禁。
2. **规避反模式 1（时序 Delta 稀疏误差爆炸）**与**反模式 3（UMA 双份权重伪换入）**：一级火箭直接物理切除参数并导出更小 `.safetensors`；二级火箭原地复用 4-bit 权重且基于当前步绝对激活 $X_t$。

## 3. Qwen3 + MLX 架构红利
- `Qwen3` 的 `q_norm` / `k_norm` 仅作用于 `head_dim=128`，与头数解耦：按 **GQA 整组**（`1 KV + G Q`）裁剪注意力头时零侵入兼容，直接按比例缩小 `cache.update_and_fetch` 分配的 KV Cache 内存。
- 强制 FFN 存活通道数 `P % 64 == 0`，与 MLX 默认 4-bit 量化组大小 `group_size=64` 零填充对齐。
- 通过 `pruned_config.json`（记录逐层异构 `intermediate_size`、`num_key_value_heads`、`num_attention_heads` 与保留层映射）+ 轻量化 `load_pruned_model` 加载器支持非均匀层剪枝并直出标准 4-bit `.safetensors`。

## 4. Milestone 1 分步交付计划（`structural_pruning/`）
1. **Step 1 (`unified_pruning_eval_suite`)**：可信五维评测基座（虚构知识盲测 QA 门禁、修复后的真滑动窗口 WikiText-2 PPL、无泄漏 HellaSwag、带 Chat Template 的开放生成与防复读指标、常驻/峰值统一内存 + KV Cache + Prefill/Decode `tok/s`）。
2. **Step 2 (`ffn_width_pruning_and_reconstruction`)**：维度一 FFN 64 对齐宽度剪枝 + `Putri` 闭式更新 `down_proj` + 单块局部 `AdamW` 重构 + 异构 4-bit 落盘加载器（`Qwen3-1.7B` 冒烟验证）。
3. **Step 3 (`gqa_head_group_pruning`)**：维度二 GQA 整组注意力头裁剪 + `o_proj` 闭式更新 + 单块局部重构，实测 KV Cache 与内存双降。
4. **Step 4 (`deep_layer_pruning_and_compensation`)**：维度三基于 Block Influence 的深层冗余层裁剪 + `Prune&Comp` 幅值断层补偿，三维合体冒烟验证。
5. **Step 5 (`qwen3_8b_3d_pruning_delivery`)**：`Qwen3-8B` 正式三维剪枝瘦身（目标 `8.2B -> ~5.5B–6.0B`，4-bit 常驻 `~3.2 GB`）、全量五维对比报告与知识沉淀。

## 5. Milestone 2 规划（二级火箭）
- 基于 Milestone 1 导出的 4-bit 瘦身模型，在 Decode 阶段提供原地 4-bit `mx.gather_qmm` 微专家动态路由（`SVDP` 低秩门控）或无损稀疏自投机模式。
