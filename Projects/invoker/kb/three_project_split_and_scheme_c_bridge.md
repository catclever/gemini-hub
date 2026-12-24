---
title: 三项目分工定案与 Invoker 方案 C（跨层稀疏突触桥 M_world）研究路线
description: 锚定三项目分工定案（Cartridge 方案 A、inner_vision 方案 B、invoker 方案 C），明确 invoker 接下来聚焦动态门槛敏化
  PoC 与跨层稀疏条件突触桥 M_world 研究。
date: '2026-11-27'
domain: architecture-ops
---

# 三项目分工定案与 Invoker 方案 C 研究路线

## 1. 三项目战略拆分（2026-11-27 拍板）
- **方案 A -> `Cartridge`**：`LSA-Cartridge v2.1` 活体书魂卡带工程化落地；消费本仓库 `#005`（`L18/L24 PP-MSAE`）与 `#012`（`Qwen-Scope W64K` 双向认知探针 + 动态门槛敏化发现）成果，优先实现 `theta_t` 失忆余温与四类卡带同炉混搭。
- **方案 B -> `inner_vision`**：先独立修复 `Qwen3-8B Model A` LoRA 的 4 处 OOM 与 `-100` 标签覆盖缺陷，补齐 `<|A_INJECT|>` / `<|A_AUDIT|>` 算子；待双端各自跑通后，再由 `Cartridge` 作为 `Model B` 与之合流。
- **方案 C -> `invoker`（本仓库）**：留守最底层原研与可解释性神经回路探索 —— 在冻结 `Qwen/Qwen3-8B` 母炉特征空间之上，验证「跨层稀疏条件突触桥 `M_world`」与「动态门槛敏化 `theta_t`」两条核心原研假设。

## 2. 本阶段下游交付边界（#005 & #012 核心资产）
- 正交母炉：
  - `alchemy/data/step3_results/winner_pp_msae_L18.safetensors`（256 MiB, `d_sae=8192`）
  - `alchemy/data/step3_results/winner_pp_msae_L24.safetensors`（256 MiB, `d_sae=8192`）
- 校准卡带：`alchemy/data/step3_results/cards_calibrated/{萧红,沈复,刘鹗}/`
- 上游发现摘要：`#012` 实证 `apply_b_dec_to_input=False`、正交认知栈（`L12+15+18+24` `ppl_ratio=1.2090, rep4=0.0078`），以及单纯注入 `c_t` 会在 4 轮内被门控归零（`81.46 -> 29.33 -> 6.33 -> 0.0`），必须将可塑性写进 `theta_t`。

## 3. Invoker 接下来两条原研线
1. **动态门槛敏化原型（`false_free_will` 验证）**：
   - 在冻结母炉上验证 `theta_t_j = theta_base_j - s_t * G_j`（`G_j = theta_base_j - q85_neutral_j`, `s_t = gamma * s_{t-1}`），用可控探针量化「上下文信息抹除后的概念敏化余温」。
2. **方案 C：跨层稀疏条件突触桥 `M_world`（`A + B -> C`）**：
   - 在不训练、不改动骨干模型权重、甚至不微调 LoRA 的前提下，研究在冻结母炉跨层 SAE 特征空间之间焊接轻量稀疏双线性/门控突触桥（例如 `L12` 前因特征群 `A` + 环境/认知门控特征群 `B` -> `L18` 因果后效特征群 `C`），探索纯符号-连续混合的微物理规则涌现机制。
