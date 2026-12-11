---
id: wan21_route_a_distill_speedup_poc_080
title: 路线 A 极速验证：Wan2.1 V2 ep20 叠加 LightX2V 步数蒸馏与 fp8_scaled 免 Swap 盲测
status: completed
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

## 验证结论
- **质量验证轨道 (Quality Verification)**:
  - **L4 单卡 5 组消融实测（`plant_0134` 银杏 + `plant_0177` 曼陀罗，隔离于 `tools/turntable_model_lab/route_a_speed_poc/`）**：
    - `Arm 1 (--fp8 --fp8_scaled, swap=0, 25s, CFG=6.0)`：显存压至 `20.74 GB`（成功免 swap），`QA=PASS`（`cast=3.0`, `iou=0.9531/0.9439`），无裸 `--fp8` 荧光绿偏色；但 L4 上单株耗时 `696.77s / 699.58s`（反比 `bf16 swap=24` 慢 ~11%）。
    - `Arm 2 (BF16 + LightX2V 6s, CFG=1.0, muls=1.0/1.0, shift=5.0)`：耗时降至 **`172.46s / 172.27s`**（提速 `3.6×`），但禁用 CFG 负向词后出现背景发灰（`cmin=216~227`, `bg_dark_or_gray`）、过饱和暗影，且 `0134` 旋向翻转为 CCW（`+130/+141`）、`0177` `iou=0.7225`。
    - `Arm 3/4/5 (fp8_scaled + LightX2V 6s/4s/37F, muls=1.15/0.8, shift=3.0)`：耗时压至 **`136.15s–188.13s`**（最快 `4.6×`），但 `0177` 出现严重卡顿跳变（`hard_cut_spike=4.037/3.232`），`0134` 出现绿偏色与半卡顿，全员 `bg_dark_or_gray`（`cmin=204~226`）。
  - **结论**：直接零训练叠加 `LightX2V` 蒸馏 LoRA 会破坏 `V2 ep20` 旋转轨迹且因 `CFG=1.0` 丢失纯白底约束；`--fp8 --fp8_scaled` 保色但 L4 无算力提速。
- **交付状态轨道 (Delivery Trace)**:
  - **Colab 计费与安全**: `psy-route-a` 已彻底关停，`colab-as kaelina sessions` 确认 `No active sessions`（`Usage rate: 0.00/hr`，余额 `2243.16 CU`）。
  - **对比图产物**: [route_a_olive_plant_0134.jpg](file:///Users/kael/.gemini/antigravity/brain/eb6f149f-2aac-4bba-9a11-4214db9e84d5/scratch/route_a_olive_plant_0134.jpg)、[route_a_olive_plant_0177.jpg](file:///Users/kael/.gemini/antigravity/brain/eb6f149f-2aac-4bba-9a11-4214db9e84d5/scratch/route_a_olive_plant_0177.jpg)、[metrics_route_a.json](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/route_a_speed_poc/out/metrics_route_a.json)。正式生产资产零改动。
