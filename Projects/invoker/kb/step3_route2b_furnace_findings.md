---
title: Step 3 Route 2B 定制 SAE 与稀疏元丹炉实测发现
description: Step 3 Route 2B 在 Qwen3-8B (Colab L4 BF16 4M tokens + Mac MLX 8-bit)
  全流程实测、p75 物理水位校准闭环与散文流形验证发现（#005 Option A）。
date: '2026-11-27'
domain: substrate-sae-corpus
---

# Alchemy v2.1 Step 3（`#005`）Route 2B 定制分区套娃 SAE 与稀疏元丹炉实测记录

- **执行时间（UTC）**：`2026-11-26 ~ 2026-11-27`（训练基线 `main@135b842`；本地校准与展示 `main@04def96`）
- **硬件与精度实测配置**：
  - Colab `NVIDIA L4 (22.03 GiB VRAM)`、`Qwen/Qwen3-8B`（`bf16`）、`d_sae=8192`（`B_content=4096` / `B_delta=4096` / `d_coarse=2048`）、`4,005,032` 流式 Token/Pass、两 Pass（`level_1+2` 与 `level_3+4`）+ `expandable_segments:True` 共耗时 `11,761.55s`，耗用 `8.23 CU`（连同首次并发上传超时释放合计 `9.00 CU`，停机后活跃 `0`）。
  - Mac 本地 Apple Silicon `BackboneAdapter("qwen3_8b", "Qwen/Qwen3-8B", precision="8bit")`（实时 `affine g64` `8.500 bpw`，严禁 4-bit）。

## 1. Stage 2：`PP-MSAE` 四级消融核心结论

- 两层均由 **`level_4_qwen_scope_warmstart`** 全面胜出：
  - **`L18`**：`FVU=0.4425`, `Cos=0.8594`, `spliced ΔCE=0.2874`, `dead=0.3199`, `ultra_dense=0.0005`, `B_delta yield=89`（纯度 `90.82%`）。
  - **`L24`**：较 Step 1 现成 `Qwen-Scope`（`ΔCE=1.4040`, `dead=0.698`）大幅逆转：**`spliced ΔCE` 降至 `0.4644`（-66.9%，通过 `≤0.60` 门限）**、`FVU=0.3517`, `Cos=0.8916`, `dead=0.2256`, **`B_delta yield=98`**（纯度 `89.91%`）。

## 2. Stage 3 & Stage 4 关键坑位与物理水位校准规律（Option A 闭环）

1. **Colab CLI 文件传输路径契约**：`colab upload`/`download` 底层调用 Jupyter Contents API（`root_dir=/`），远端路径须显式以 `content/...` 开头；单文件大于 ~100MB 须拆分为 `<=28 MiB` 分片且每批不超过 `3-4` 个并发上传/下载。
2. **Colab `L4 22.03 GiB` 显存安全线**：承载 `Qwen/Qwen3-8B` BF16（`~15.6 GiB`）时，两 Pass 并训两层各 2 个 SAE（共 `4 SAEs`）须将 `d_sae` 控在 **`8192`**（总峰值 `<21 GiB`），并在 Pass 末尾执行 `to("cpu") + empty_cache()`。
3. **平均池化进 JumpReLU 会抹平稀疏激活与元丹炉水位（核心发现）**：
   - 将段平均隐状态 `mean_t(h_t)` 直接送入 `JumpReLU` SAE（`theta ≈ 2.8 @ L18, 6.8 @ L24`）会把 `31/32` 稀疏词级修辞特征压零；且原 `export_cartridge_v2_card` 用近零预测值覆写 `target_levels` 至 `0.05` 地板，导致早期 `α=1.5` 几乎无操控增量。
   - **修复方案（`main@04def96`）**：先对非 Sink Token 级激活逐个过 `JumpReLU` 再聚合，并以正激活 Token **`p75` 分位数**作为物理基准水位（仅在 `meta_furnace` 向量非退化时做 `[0.75, 1.35]` 相对调幅），校准后 `L18/L24` 水位均值跃升至 `4.61–5.05 / 13.26–19.17`。
4. **体裁流形差异与 `α ∈ {3.5, 5.0}` 本地 MLX `8-bit` 实证**：
   - 强工具格式提示词（如写代码交接、排错）会锁定 `Qwen3-8B Instruct` 的 Markdown 清单范式；在 6 道无提示剧透散文随笔题上，`group_b_threshold_band`（`band_sigma=1.0`, `max_delta_ratio=0.22`）表现抢眼：**萧红（`α=5.0`）命中率 `66.7% → 100%`（概率 `0.4734 → 0.5264`）**、**刘鹗（`α=3.5`）命中率 `16.7% → 50.0%`（概率 `0.2446 → 0.4057`）**、**沈复（`α=5.0`）概率 `0.0684 → 0.0977`**，全部保持 `WMT21 ppl_ratio = 1.0007–1.0079` 与 `rep4 < 0.0022`。
