---
id: wan21_route_a_distill_speedup_poc_080
title: 路线 A 极速验证：Wan2.1 V2 ep20 叠加 LightX2V 步数蒸馏与 fp8_scaled 免 Swap 盲测
status: active
priority: high
tags:
- turntable
- wan21
- speedup
- colab
session: conversation://eb6f149f-2aac-4bba-9a11-4214db9e84d5
---

# 路线 A 极速验证：Wan2.1 V2 ep20 叠加 LightX2V 步数蒸馏与 fp8_scaled 免 Swap 盲测

## 任务目标与背景
目标：在不牺牲 440px 手绘水彩细叶与黑墨线质量的前提下，验证将 Wan2.1-I2V-14B + V2 ep20 LoRA 单株推理耗时从 ~10.4 分钟（L4）压缩至 20-90 秒级的路线 A 方案。

实验矩阵（标杆样本：plant_0134 银杏 + plant_0177 曼陀罗，seed=42，隔离于 tools/turntable_model_lab/route_a_speed_poc/，严禁触碰正式资产）：
1. arm1_fp8scaled_25s_49f：纯 V2 ep20 + `--fp8 --fp8_scaled`（blocks_to_swap=0，区别于 Graveyard 中导致荧光绿偏色的裸 --fp8），验证零 PCIe 搬运提速与色彩保真；
2. arm2_bf16_distill_6s_49f：纯 BF16 + V2 ep20 + LightX2V I2V-14B Step+CFG 蒸馏 LoRA（校验/转换 musubi-tuner LoRA 键名确保双 LoRA 真实合并），6 steps, CFG=1.0；
3. arm3_fp8scaled_distill_6s_49f：`--fp8 --fp8_scaled` (swap=0) + V2 ep20 + LightX2V 蒸馏 LoRA，6 steps, CFG=1.0；
4. arm4_fp8scaled_distill_4s_49f：同 arm3 压缩至 4 steps；
5. arm5_fp8scaled_distill_6s_37f：plant_0134 测试 37 帧 (4x9+1) 验证 RoPE 能否闭合 360°。

参考规范：kb/wan21_turntable_lora_v2_recipe.md, kb/video36_persistent_colab_and_qa_calibration.md, kb/graveyard/musubi_wan21_bf16_lora_cpu_oom_and_fp8_cast.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
