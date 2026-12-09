---
id: phase1_v2_dual_head_masked_charencoder_distill_058
title: Phase 1 v2 全掩码双头 TinyCharEncoder（去词袋化语义头 + 原生正交等方差 32-D 字符子空间头）重构
status: completed
priority: high
tags:
- phase1
- char-encoder
- subspace
- contrastive
session: conversation://ce5e032f-64e2-4311-974a-55cddb715c0d
---

# Phase 1 v2 全掩码双头 TinyCharEncoder（去词袋化语义头 + 原生正交等方差 32-D 字符子空间头）重构

## 任务目标与背景
重构 Phase 1 v2 TinyCharEncoderCUDA (model/phase1_charencoder_cuda.py, training/train_phase1_charencoder_cuda.py)：(1) 全程强制 attention_mask（消除无掩码 PAD 污染）；(2) 双头分流架构：句级语义头对齐 Phase 0 v3 z_god + 五师关系矩阵，新增句内词块打乱硬负样本对比 L_order 与非对称下一句方向对比 L_next（破除 0.732 打乱自余弦词袋化）；(3) 原生内置正交 32-D 字符锚点子空间头 char_subspace_proj(1024->32)，在有效字符位施加去均值 VICReg 等方差/去相关正则 + Stiefel 正交约束 + 字符身份锚定，从根源消灭 PC1 87.5% 方差垄断。参考 kb/full_pipeline_isotropic_god_and_dual_head_encoder_blueprint.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (双轨验收)
1. **质量验证 (Quality Verification)**:
   - 命令: `.venv/bin/python3 dev_tests/test_phase1_v2_dual_head_charencoder.py` (Exit Code: `0`)
   - 实测证据:
     - `[Test 1]` PyTorch & MLX 双端 `encode_tokens` / `encode_char_subspace` / `encode_dual` 对 `<PAD>` 自动掩码严格不变（填充尾改动最大偏差 `0.0e+00`，`<PAD>` 位置向量范数 `0.0e+00`）。
     - `[Test 2]` 旧版 Phase 1 Safetensors 权重向后兼容无损加载（偏差 `0.00e+00`）。
     - `[Test 3]` 100 步双头蒸馏收敛实测：`z_god_cos: 0.0198 -> 0.9982`、词序乱序余弦 `shuffled_order_cos: 0.9987 -> 0.0446`、`order_discrim_acc: 1.00`；32-D 字符锚点子空间 `subspace_pc1_var_ratio: 0.1576 -> 0.0362` (逼近理想各向同性 $1/32 = 3.125\%$，根除旧版 `93.5%` PC1 垄断)、`PR: 13.52 -> 31.77 / 32`、`char_top1_acc: 1.0000`。
2. **交付追溯 (Delivery Trace)**:
   - 已原子合并至主干 `main`：
     - `model/phase1_charencoder_cuda.py`, `model/phase1_charencoder_mlx.py`
     - `training/losses/char_encoder_v2_loss.py`
     - `training/train_phase1_charencoder_cuda.py`
     - `dev_tests/test_phase1_v2_dual_head_charencoder.py`

- 远端发布追溯: Commit `9b126a646701e5fadbf2a07a0b33dce33d2d6b18` (`9b126a6`) 已推送至 `origin/main` (`e24ac73..9b126a6`)，工作树干净，`training/core` 子模块零侵入。
