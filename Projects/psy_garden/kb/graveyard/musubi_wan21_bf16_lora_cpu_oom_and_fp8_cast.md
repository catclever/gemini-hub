---
title: musubi-tuner Wan2.1 BF16+LoRA 合并 CPU OOM 陷阱及 FP8 偏色根因
description: musubi-tuner==0.3.6 在 blocks_to_swap>0 下加载 bf16 DiT 合并 fp32 LoRA 时因漏传
  dit_weight_dtype 引发 84GB CPU OOM (rc=-9)，以及未开 --fp8_scaled 的 --fp8 推理导致严重荧光绿偏色的隔离诊断与修复方案。
date: '2026-12-04'
---

### 现象与触发条件
在无 Swap 的 Colab A100-40GB（`83.47 GB` Host RAM）上使用 `musubi-tuner==0.3.6` 的 `wan_generate_video.py` 执行纯 `bf16` Wan2.1-I2V-14B（`wan2.1_i2v_480p_14B_bf16.safetensors`）+ `fp32` LoRA 合并推理，并开启 `--blocks_to_swap 8`（不用 `--fp8` / `--fp8_scaled`）时，进程会在 `Loading state dict without FP8 optimization` -> `Casting model weights to torch.bfloat16` 时刻被 Colab OOM Monitor 立即 SIGKILL（`rc=-9`）。

### 精确代码根因
1. [model.py] `load_wan_model()` 调用 `load_safetensors_with_lora_and_fp8()` 时**漏传 `dit_weight_dtype=dit_weight_dtype`**（默认 `None`）。
2. 当 `blocks_to_swap > 0`（`move_to_device=False`）且无 `--fp8_scaled` 时，`lora_utils.py` 中 `weight_hook_func()` 将 `bf16` 基础权重（28 GB）加上 `fp32` 的 `(up_weight @ down_weight)` 后隐式升格为 **`float32`（约 56 GB）**，且原代码仅对 `original_dtype.itemsize == 1`（fp8）转回原精度，未传 `dit_weight_dtype` 导致 `sd` 以 56 GB `fp32` 驻留 CPU RAM。
3. 随后 `model.load_state_dict(sd, strict=True, assign=True)` 与 `model = model.to(torch.bfloat16)` 同时为 28 GB `bf16` 副本分配内存，`56 + 28 = 84 GB` 超过 83.47 GB 无 Swap 上限触发 `rc=-9`。

### 根治方法（已在 `phase2_bf16_reinfer.py` 实证验证）
1. 在 `musubi_tuner/wan/modules/model.py` 的 `load_wan_model()` 调用 `load_safetensors_with_lora_and_fp8()` 时补传 `dit_weight_dtype=dit_weight_dtype,`，并在 `assign=True` 后立即 `del sd`。
2. 在 `musubi_tuner/utils/lora_utils.py` 的 `weight_hook_func()` GPU→CPU 回传前加精度守卫：`if not fp8_optimization and dit_weight_dtype is not None and model_weight.dtype != dit_weight_dtype: model_weight = model_weight.to(dit_weight_dtype)`。
3. **实测效果**：修复后 Colab A100 Host RAM 峰值从爆死（>83.5 GB）降至 **`14.3 GiB / 85.5 GiB`**（可用 `71+ GiB`），GPU 峰值 **`29.41 / 40.0 GiB`**，5 条 512x512@81 推理全部稳定通关；同时证明不带 `--fp8_scaled` 的 `--fp8` 推理会引发严重荧光绿黄偏色，而纯 `bf16` 推理可 100% 根除色偏。
