---
title: '#081 1024-D 正交结构聚类头与竞争软聚类池化器后训练验证'
description: 'Verification #081 (local MPS, HF_HUB_OFFLINE=1, zero repo edits, 262.6s):
  1024-D OrthogonalStructClusterHead (||W_eff @ W_char.T||_F < 1e-6) + 4-Slot Attention
  Pooler post-trained on P1 v2 step_16000 using 1-to-1 char-level RoBERTa Perturbed
  Masking (1200 train / 200 val clauses, 18 unseen probes). Tier 1 (frozen P1) lifts
  unseen Spearman from 0.308 to 0.614, non-adj inversion acc (|i-j*|>=3) from 0.281
  to 0.432, and passive long-range V2->Patient from 1/8 to 8/8 (margin +0.121), proving
  full P1 retrain is unnecessary. Tier 2 (unfreeze top-2 P1 layers with h_sub + z_god
  preservation) reaches Spearman 0.641 / 0.573 and 12/12 complex probes (8/8 passive
  + 4/4 ba) while preserving 32-D h_sub at 0.999369 and z_god at 0.998856. Caveat:
  SlotAttention mostly acts as a 4-chunk left-to-right phrase segmenter (active 4.00,
  mod +0.0596; separates SVO vs passive cos 0.49-0.70, while 猫追老鼠 vs 老鼠追猫 remains
  0.936) and RoBERTa char PM scored 0/4 on Ba probes.'
date: '2026-11-23'
---

# 1024-D 正交结构聚类头与竞争软聚类池化器后训练验证 (#081)

> 脚本与报告：`brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_cluster_verify_081/`（`verify_081.py` / `report_081.md` / `report_081.json`）。严格离线零下载（`HF_HUB_OFFLINE=1`），零改动仓库文件，MPS `1000` 步 × `batch_size=32`，全流程 `262.6s`。

## 1. 设置与监督信号
- **底座权重**：`charencoder_pt_v2_step_16000`（`p1_step16000_compact.pt`）。
- **监督信号**：本地 `hfl/chinese-roberta-wwm-ext`（7–11 层平均）纯单字 1-to-1 Perturbed Masking 矩阵（`M_dir` / `M_sym`），采样 `1,200` 训练句 + `200` 未见验证句（`len 8..18`，50% 含句式虚词 + 50% 随机，完全隔离 18 条探测句：`leaked_probe_sentences=0`、`val_train_overlap=0`）。
- **结构头**：直接读取中心化 1024-D `h_tokens - char_token_mean`，经 `W_eff = W_raw - (W_raw @ Q_char.T) @ Q_char` 严格正交投射至 256-D + 2 层 Pre-LN Transformer + `S_sym` / `S_dir` + 4 槽位 `SlotAttentionPooler`（3 轮竞争迭代 + 不对称 `[u_tok, u_head, u_dep]` 槽位句向量 `z_sent_struct`）。
- **两档对比**：
  - **档 1（`arm1_tier1_frozen_p1`）**：100% 冻结 P1，只训结构头与槽位池化器（`72.6s`）。
  - **档 2（`arm2_tier2_unfreeze_top2`）**：冻结 `L0–L3`，放开 `L4–L5 + final_ln`，加双保真锚定 `10 * MSE(h_sub) + 5 * (1 - cos(z_god))`（`122.6s`）。

## 2. 定量实测结果（200 未见句 + 12 条复杂被/把字句）

| 模型 / 档位 | Spearman $\rho$ (sym / dir) | 跨距倒挂胜率 (`\|i-j*\|>=3`) | Slot 模块度 (活跃槽) | 被字句长距 (`8` 句) | 把字句 (`4` 句) | 12 句总分 (sym / dir) |
|---|---|---|---|---|---|---|
| RoBERTa Teacher | 1.0000 / 1.0000 | 1.000 (139/139) | N/A | 7/8 [+0.015] | 0/4 [-0.014] | 7/12 / 9/12 |
| Arm 0: 冻结 P1 (`full_1024`) | 0.3031 / N/A | 0.266 (37/139) | N/A | 1/8 [-0.074] | 4/4 [+0.169] | 5/12 / N/A |
| Arm 0: 冻结 P1 (`h_perp`) | 0.3083 / N/A | 0.281 (39/139) | N/A | 1/8 [-0.075] | 4/4 [+0.172] | 5/12 / N/A |
| **Arm 1: 档 1（冻结 P1 外挂）** | 0.6139 / 0.5617 | **0.432 (60/139)** | +0.0596 (4.00) | **8/8 [+0.121]** | 1/4 [-0.074] | 9/12 / 9/12 |
| **Arm 2: 档 2（放开顶层 2 层）** | **0.6411 / 0.5733** | 0.410 (57/139) | +0.0596 (4.00) | **8/8 [+0.099]** | **4/4 [+0.097]** | **12/12** / 10/12 |

- **正交性与双空间保真（200 未见句 / 2,926 token）**：
  - `||W_eff @ W_char.T||_F`：`arm1 = 9.482e-07`、`arm2 = 9.605e-07`（严格正交于 32-D 字空间）。
  - `arm2` 保真度：`h_sub` 32-D 余弦均值 **`0.999369`**（最小 `0.981711`），`z_god` 余弦均值 **`0.998856`**（最小 `0.998111`）。

## 3. 核心结论与客观局限
1. **不需要从头重训 P1**：
   - **档 1（完全冻结 P1）** 已把未见句 Spearman 从 `0.308 -> 0.614`，被动长距（`V2` 更近句首受事而非相邻施事）从 `1/8 -> 8/8`（如 `老鼠被猫吓得逃跑`：`逃` 对 `老/鼠` `-0.14/-0.06 > 猫 -0.32`），说明 P1 `step_16000` 冻结底座已经保留了足够让轻量外挂头提取结构抱团的上下文线索。
   - **档 2（放开顶层 2 层）** 在几乎完全无损 32-D 字头（`0.9994`）和 `z_god`（`0.9989`）的前提下，进一步把 `Spearman` 拉到 `0.641`，并同时保住把字句 `4/4`（12 句总分 `12/12`）。
2. **两个仍待优化的现象（不夸大）**：
   - **SlotAttention 目前主要学成了「4 块顺序短语切分器」**：在未见句上虽全部激活 `4.00` 槽位（模块度 `+0.0596`），但受 `slot_balance` 均分损失影响，槽位大多按左到右连续切分（如 `老鼠:S3 被猫:S0 吓得:S1 逃跑:S2`；抽检 10 条未见句仅 2 条跨距同槽）。因此句级 `z_sent_struct` 能清晰拉开主动 vs 被动（`cos(猫追老鼠, 猫被老鼠追) = 0.491 / 0.703`），但 `猫追老鼠` 与 `老鼠追猫` 仍接近（`0.931 / 0.936`）。
   - **RoBERTa 单字掩码图在把字句补语上偏弱**：RoBERTa 教师自身在 `BA_PROBES` 仅 `0/4`，致使纯靠老师监督的档 1 在把字句掉到 `1/4`，而档 2 借助 P1 原生邻近特征保持了 `4/4`；跨距倒挂总准确率虽从 `0.266` 提至 `0.41~0.43`，离 `1.000` 仍有提升空间（可用更大语料/去掉 `slot_balance` 强均分进一步优化）。
