---
title: 方案 A：LSA-Cartridge v2.1 活体书魂卡带与上游母炉接入规范
description: 定义方案 A（Cartridge v2.1 活体书魂卡带）架构、上游 Qwen3-8B 双层母炉资产路径、三项必改数学协议（b_dec 分流、双向逻辑、动态门槛敏化
  theta_t）及四类卡带同炉混搭规格。
date: '2026-11-27'
---

# 方案 A：LSA-Cartridge v2.1 活体书魂卡带与上游母炉接入规范

## 1. 项目定位（三项目拆分定案）
- **Invoker (`magician`)**：上游母炉炼金工坊，负责多楼层正交母炉与跨层稀疏突触研究。
- **Cartridge (本项目 · 方案 A)**：**活体书魂卡带运行时** —— 接收 Invoker 产出的双层/多楼层母炉与校准卡带，将 `Style / Cognition / Concept / Logic` 四种特征卡跨卡混搭于同一冻结母炉中，并在推理循环中演化出「局部微弱记忆余温与失忆后性格惯性（False Free Will v2）」。
- **inner_vision (方案 B)**：先独立修通 `Qwen3-8B` `Model A` 客观世界引擎 LoRA，待双端成熟后再由 Cartridge 作为 `Model B` 叙事侧对接。

## 2. 上游实证母炉与校准卡带清单（来自 `invoker` `#005` & `#012`）
1. **双层正交母炉（256 MiB / 层，8-bit MLX `Qwen/Qwen3-8B` 已验证通过）**：
   - `/Users/kael/workbench/magician/alchemy/data/step3_results/winner_pp_msae_L18.safetensors`（配 `_config.json`，`d_sae=8192`，`B_content [0:4096]` + `B_delta [4096:8192]`）
   - `/Users/kael/workbench/magician/alchemy/data/step3_results/winner_pp_msae_L24.safetensors`（配 `_config.json`，`d_sae=8192`）
   - 四层混合栈实证（`L12+L15 Qwen-Scope W64K` + `L18+L24 PP-MSAE`）：`WMT21 ppl_ratio = 1.2090`，`rep4 = 0.0078`（零失语零复读），萧红卡带探针命中概率从 `0.8032` 升至 `0.8766`。
2. **参考校准卡带与导出规范**：
   - 校准卡带样例：`/Users/kael/workbench/magician/alchemy/data/step3_results/cards_calibrated/{萧红,沈复,刘鹗}/`
   - 协议参考实现：
     - `/Users/kael/workbench/magician/alchemy/sae_forge/cartridge_exporter.py`
     - `/Users/kael/workbench/magician/alchemy/sae_forge/vertical_cognition_probe.py`
   - 本地模型缓存：`/Users/kael/Library/XDG/data/ai-models/HF`

## 3. Cartridge v2.1 必改三项数学协议（来自 Invoker `#005` / `#012` 实证）
1. **编码偏置对齐（`apply_b_dec_to_input = False`）**：
   - 严禁盲目套用 `x - W_enc @ b_dec` 或先验 `x - b_dec` 再投影（实测在 Qwen3-8B L20 中文语料上会使 FVU 从 `0.4107` 恶化至 `0.9656`）。
   - 必须读取母炉 `_config.json` 中的 `apply_b_dec_to_input` 字段按炉分流：`False` 时直接计算 `pre = x @ W_enc + b_enc`，仅在明确为 `True`（如部分 Gemma Scope 架构）时减 `b_dec`。
2. **正负双向门槛与残差注入分离**：
   - `Qwen-Scope W64K`（`L12/L15/L18`）在因果逻辑与认知方向上的差分方差捕获率为 `80.2%–85.9%`（`cos = 0.92–0.93`），显著高于 `PP-MSAE L18 B_delta` 的 `20.31% / 23.89%`。
   - 逻辑/认知卡带需同时支持高激活正特征与抑制基线特征的双向调节（如 `qwen_scope_L15_L18_bidir` 将两难抉择净极性从 `-0.3` 翻转至 `+0.3`），且多楼层联用时需注意下游 `L24` 文风写回会覆盖上游 `L12+L15` 视觉特征抑制，需通过每层独立增益包络解耦。
3. **动态门槛敏化（False Free Will v2）取代单纯 `c_t` 加水**：
   - Invoker `#012` 实验 4 实测：只调激活水位 `c_t` 时，`||c_t - c_base||_2` 沿 `81.46 -> 29.33 -> 6.33 -> 0.0` 断崖衰减，原因是下游门控会在 `pre < theta - bw` 时将弱记忆特征直接归零。
   - 正确范式：保留余温信号 `s_t in [0, 1]`（按轮衰减 `s_t = gamma * s_{t-1}`），**直接下调门控门槛**而非硬抬特征值：
     `theta_t_j = theta_base_j - s_t * G_j`，其中 `G_j = theta_base_j - q85_neutral_j`。
   - 效果目标：即使外显记忆（如「邻居昨天送过橘子」）被从上下文窗口抹除（失忆），敏感化的概念/情绪门槛仍保留潜意识偏向惯性（如对橙色/果香/慷慨意象更易触发）。

## 4. 四类卡带同炉热混搭规格
- **同一冻结骨干 `Qwen/Qwen3-8B` + 双层/多楼层共享母炉**之上，`manifest.json (2.0)` 统一挂载四类卡槽：
  1. `Style`（L18/L24 `B_content` 文风叙事特征）
  2. `Cognition`（L15/L18 视角与认知决策特征）
  3. `Concept`（具象意象与记忆锚点特征）
  4. `Logic`（跨句推理约束与倾向门控特征）
- 每槽提供可独立缩放的稀疏特征掩码与 `G_j` 敏化向量，由 `play.py` 在对话轮次间做有界增益合路与 `theta_t` 衰减更新。
