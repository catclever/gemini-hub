---
title: LSA-Cartridge v2 双后端统一架构与卡带协议规范
description: LSA-Cartridge v2 对称双后端（MLX + PyTorch/CUDA）核心架构规范：Qwen-Scope SAE 三级去偏切片、b_dec
  中心化折叠、保残差 Soft Clamping 与两阶段 Top-128 KL 蒸馏协议（已移除 v1 卡带兼容）。
date: '2026-11-30'
---

## 1. 架构定位与分工边界

`LSA-Cartridge v2` 采用 **“本地 Mac (Apple M2 Max · MLX) + 云端 Colab (CUDA · PyTorch) 对称双后端统一架构”**，在不微调底座权重的前提下，通过三层潜空间热插拔组件注入文学作品神韵与世界观哲理：
- **严格边界**：仅使用开源现成预训练 SAE（首选阿里官方 `Qwen-Scope`：`Qwen/SAE-Res-Qwen3.5-27B-W80K-L0_50` / `L0_100` Instruct 原生残差流 TopK SAE，及 `Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_100`），不从头训练 SAE，不引入重型 `sae-lens` 运行时依赖。

## 2. 统一后端抽象层 (`pipeline/backends/`)

命令行统一暴露 `--backend {auto,mlx,torch}`（`auto` 优先检测 CUDA -> Apple Metal MLX -> CPU）：
- **`MLXBackend`**：基于 `mlx.core` + `mlx_lm`。严格使用 **类级 Monkey Patching**（替换 `type(layers[0]).__call__` 与 `type(embed_tokens).__call__`，配合实例标记属性过滤），训练阶段使用 `@mx.compile`。
- **`TorchBackend`**：基于 `torch` + `transformers`。兼容纯文本与多模态外壳（如 `Qwen3.5` 的 `model.language_model.layers` / `model.model.layers` 自动寻址），支持 `--precision {auto,bf16,fp16,8bit,4bit}` 自适应加载、`register_forward_hook` 与 `gradient_checkpointing`。

## 3. Style v2：三级去偏解剖 + 子字典切片 + 保残差 Soft Clamping

1. **离线编码与中心化折叠 (`pipeline/libs/sae_loader.py` & `pipeline/assembler.py`)**：
   - 提取正负成对句整句**非特殊控制 Token 序列**的目标层残差流激活。
   - 兼容 `Qwen-Scope` TopK SAE（`.pt` 字典含 `W_enc [d_sae, d_model]`, `W_dec [d_model, d_sae]`, `b_enc [d_sae]`, `b_dec [d_model]`）与 JumpReLU SAE（`.safetensors` / `.npz`）。
   - 离线解剖完整编码：`z = (x - b_dec) @ W_enc.T + b_enc`，经 Top-K（或 `theta` 门限）+ ReLU 得稀疏激活 `f`。
   - **三道去偏滤网**：
     - 滤网 ① 同话题正负差分对冲：`delta_mean = mean(f_pos) - mean(f_neg)`，`delta_freq = P(f_pos > 0) - P(f_neg > 0)`；
     - 滤网 ② 跨样本一致性：正样本激活句子占比 `>= 0.25`（样本极少时自适应保底）；
     - 滤网 ③ LLM 语义终审：对候选 Top-100 特征汇总最高激活片段，调用 `LLMClient` 分类 `COGNITION_RHETORIC_SYNTAX` vs `CONCRETE_ENTITY_TOPIC`，硬剔除具象实体与话题特征，保留 `M`（默认 32）个风格特征 `F_style`。
   - **子字典切片与偏置折叠**：
     - `W_enc_slice = W_enc[F_style, :]` (`[M, d_model]`)
     - 将 `- W_enc_slice @ b_dec` 折叠进编码偏置：`b_enc_slice = b_enc[F_style] - W_enc_slice @ b_dec` (`[M]`)
     - `W_dec_slice = normalize_cols(W_dec[:, F_style])` (`[d_model, M]`，列单位化；若原解码列模长非 1，将列范数吸收进特征尺度以确保激活水位物理一致)
     - `theta_slice` (`[M]`)：JumpReLU 原生门限，或 TopK SAE 入选特征进入全局 Top-K 时的经验下界分位数（如 10% 分位）
     - `target_levels` (`[M]`)：正样本非零激活的 75% 分位数 `c_i`
   - 导出 `style_sae_slice.safetensors`（`~500-700 KB`）与 `style_features_report.json`。

2. **在线保残差 Soft Clamping (`play.py` / `evaluate.py`)**：
   - `z = x @ W_enc_slice.T + b_enc_slice`
   - `f = relu(z) * (z > theta_slice)`
   - `delta_f = alpha * (softplus(beta * (c - f)) / beta) * m_clamp`
   - `delta_x = delta_f @ W_dec_slice.T`，施加安全模长夹断 `||delta_x||_2 <= max_delta_ratio * ||x||_2`（默认 `0.25`）
   - `x' = x + delta_x`（100% 保留完整 SAE 重构误差 `e`，跳过 `<bos>`, `<|im_start|>`, `<|im_end|>` 等特殊控制 Token，Prefill 阶段仅在末尾生成触发位或 Decode 步生效）。

## 4. Logic v2：去专名困境增广 + 两阶段离线 Top-128 KL 蒸馏

1. **数据增广 (`pipeline/logic_miner.py`)**：基于核心世界观法则合成 100~300 条脱离原著角色名与场景的现代日常开放式困境提问。
2. **阶段 A（免梯度软目标采集）**：单模型挂世界观 System Prompt 对 `q_k` 生成去专名回答 `y_k`，离线缓存回答区间每步 `Top-128 Logits (fp16)` 与 `Top-128 Token IDs (int32)`（跨端通用 `.safetensors` / `.npz`）。
3. **阶段 B（单模型流形内 KL 训练）**：
   - 从世界观摘要核心词真实 `embed_tokens` 采样/分段池化初始化 `soft_prompt [20, d_model]`，记录词表平均行模长 `r_0`。
   - 损失函数：`L = T^2 * KL(softmax(z_T_top128 / T) || softmax(z_S_selected128 / T)) + lambda_norm * mean((||p_t||_2 - r_0)^2)`（默认 `T = 2.0`, `lambda_norm = 0.01`）。

## 5. Manifest v2.x 与 Concept 收敛

- `Concept` 默认设为 `mode: "lexical_match_only"`（仅输入含对应词条时局部施加词义偏移，或默认全局系数为 `0.0`），杜绝跨场景概念污染。
- `manifest.json` 严格要求显式 `"version": "2.x"`（如 `"2.0"` / `"2.1"` / `"2.2"`），所有卡带权重均须为 `.safetensors` 格式；`Cartridge v1` 格式（缺省 `version`、`"1.0"`、`repe_vector`、`global_vector` 及卡带 `.pt` 权重回退）已彻底移除并在加载时直接抛出 `ValueError`。
