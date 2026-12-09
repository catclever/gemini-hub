---
title: Phase 4 v4 50k 验毒实测总结与机理诊断 (#094)
description: 'Phase 4 v4 (K=4 pure semantic slots + 4-round anchor locking + 32-D
  pointer) 50k empirical report on A100: CharAcc jumped 33.8%->57.2%, Long 17.7%->41.4%,
  RT z_god 0.864, Val-1000 Sem R@1 95.4%, EntityRecall 50.0%. Found length-head scale
  sensitivity in cavity arm (val_oracle 66.4% vs 48.9% pred), NonStut 97.8% stutter
  residue, and 50k Chinese long-clause typo gap.'
date: '2026-12-08'
---

# Phase 4 v4 (`K=4` 零泄露纯语义槽 + 4 轮锚点结晶 + 32-D 专名指针) 50k 验毒实测结论 (`#094`)

## 1. 实验配置与资源追踪
- **Git Commit**: `3cd1c6c` (`model/phase4_v4_anchor_flow_cuda.py`, `evals/verify_phase4_v4_anchor_50k.py`, `tests/test_phase4_v4_anchor_flow.py`, `tests/test_verify_phase4_v4_anchor_50k.py`)
- **硬件与耗时**: Colab A100-SXM4-40GB (Round 3，`v4_k4_anchor_clean` `1505.9s`，`v4_k4_anchor_cavity` `1529.7s`，各自 10,000 steps / batch 128；总 CU 消耗含前序中断 L4 轮次共计 `16.12 CU`，余额 `1226.52 CU`，`Usage rate: 0.00/hr`, `Active assignments: 0`)
- **核心约束核验**:
  - `K=4` 纯语义槽经 `project_out_char_subspace_strict` 剥离 32-D 字面子空间后最大残留：`5.36e-07` (`< 1e-5` 硬指标)
  - 真实 `A_active` 仅包含 `orig_ctx_text` (`max_active_len=192`)，严禁拼接自生成历史意群
  - Drive 存档：`gdrive_catclever:hollyshit/evals/p4_v4_anchor_50k/`（含 `phase4_v4_anchor_report.md/.json` 及双臂 194.8 MB `.pt`）

## 2. 核心 3 轴改写记分卡实测数据 (1,000 Unseen Val)

| Arm | CharAcc (Pred/Ora) | Short<=32 | Long 33-88 | BigramF1 (Overall/Long) | OrderRet | RT z_god (raw/wht) | Val-1000 Sem R@1 / R@5 / MRR | Role-Swap SemDiscAcc | EntityRecall (micro/macro) | Cavity85 (Alpha=0.85) | NonStut |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `#093 cplus_bidir_clean` (基线) | `33.8% / 41.7%` | `40.7%` | `17.7%` | `0.401 / 0.302` | `0.631` | `0.748 / 0.635` | `-` | `-` | `-` | `0.261` | `98.8%` |
| **`#094 v4_k4_anchor_clean` (4-round)** | **`57.2% / 66.8%`** | **`64.1%`** | **`41.4%`** | **`0.620 / 0.528`** | **`0.786`** | **`0.864 / 0.802`** | **`95.4% / 98.4% / 0.968`** | `70.0% (+0.0070)` | **`50.0% / 53.2%`** | `0.404` (`SemR@1=92.0%`) | `97.8%` |
| `#094 v4_k4_anchor_clean` (1-round) | `55.6% / -` | `62.5%` | `39.8%` | `0.602 / 0.502` | `0.781` | `0.849 / 0.780` | `93.3% / 97.1% / 0.950` | `-` | `47.2% / 50.2%` | `-` | `98.1%` |
| `#094 v4_k4_anchor_clean` (chunk_only) | `56.8% / -` | `63.8%` | `40.5%` | `0.618 / 0.528` | `0.784` | `0.864 / 0.801` | `95.3% / 98.3% / 0.968` | `-` | `48.9% / 52.3%` | `-` | `97.8%` |
| **`#094 v4_k4_anchor_cavity` (4-round)** | `48.9% / 66.4%` | `56.3%` | `31.6%` | `0.610 / 0.520` | `0.775` | **`0.865 / 0.802`** | `94.7% / 98.1% / 0.962` | `60.0% (+0.0043)` | `45.1% / 46.7%` | **`0.498`** (`SemR@1=92.5%`) | `97.6%` |
| `#091 oracle_h_tokens` (上界参考) | `57.4% / 74.6%` | `67.7%` | `34.2%` | `0.844 / 0.732` | `0.911` | `0.962 / 0.948` | `-` | `-` | `-` | `0.778` | `-` |

## 3. 四大关键机理诊断
1. **`K=4` 纯语义槽破除信息压缩瓶颈**：无任何 32-D 字面泄漏 (`5.36e-07`) 的条件下，Overall CharAcc 从 `#093` 的 `33.8%` 跃升至 **`57.2%`**，长句 `33-88` 字符从 `17.7%` 飙升至 **`41.4%`**（超越 `#091 oracle_h_tokens` 的 `34.2%`），`Val-1000 Sem R@1` 达 **`95.4%`**，`RT z_god` 突破 **`0.864`**。
2. **4 轮自信度锚点回填全项碾压 1 轮**：对比 `1-round (12 steps)`，`4-round (4x4 steps)` 在几乎同耗时下全面提升：`CharAcc 57.2% vs 55.6%`、`BigramF1 0.620 vs 0.602`、`RT z_god 0.864 vs 0.849`（1-round 未过 `0.85` 门槛）、`Sem R@1 95.4% vs 93.3%`、`EntityRecall 50.0% vs 47.2%`。
3. **揭秘 `cavity` 臂 `CharAcc` 下降 `-8.3 pp` 的真实原因（重要 Bug/Design 发现）**：
   - `v4_k4_anchor_cavity` 在 `val_oracle` 长度下达到 **`66.4% CharAcc / 0.628 BigramF1 / 0.869 RT`**，几乎与 `clean` 的 **`66.8% / 0.627 / 0.866`** 完全一致！且 `Cavity85`（`Bigram 0.498 vs 0.404`、`CharAcc 32.3% vs 22.8%`）显著更抗噪。
   - Pred 长度下 `cavity` 跌到 `48.9%` 完全是因为 `AnchorV4ChunkLengthPredictor` 直接吃了未经 `F.normalize` 的球面缩放后 `z_chunk` 和 `sem_slots`，导致长度损失未收敛（`loss_len=0.2764` vs `clean` 的 `0.0093`，`LenMAE=1.053` vs `0.636`），预测错 1~2 字使整句字符对位全偏。**修复方法：长度预测头输入端强制先做 `F.normalize(..., dim=-1)`（或在无缩放 clean 向量上计算长度损失）。**
4. **当前尚未达到 1.6M 完美毕业态的三项显性短板**：
   - **(a) 长难罕见中文句错字/生造词仍明显**：虽 `Val Sem R@1 = 95.4%`（因为靠 `50%` 左右命中的关键字符即可在千选一检索胜出），但 `33-48` 字未见长句与 5 组中文 Role-Swap 句（50k 数据里几乎零覆盖，训练集 `CharAcc=73.4%` vs 验证集 `57.2%` 存在明显小数据稀疏缺口）仍出现 `广务/士背/筑1` 等错字汤，且 `Role-Swap SemDiscAcc` 仅 `70.0%`。
   - **(b) `NonStut = 97.8%`（差 0.2~1.2 pp 过 `98%/99%` 线）**：连续空间 MaskGIT 多轮回填边界处仍有偶发相邻重复字（`：：`、`到到`、`w we`），当前 `adj_cos` 只约束 `x1` 未在隐式字符 logit 上惩罚重字。
   - **(c) 上下文实体复制率 `EntityRecall = 50.0%`（`mean p_copy = 0.120`）偏保守**：仅靠极弱的字符级 `loss_gate` 监督（末段 `1e-6`），模型在上下文出现新专名时倾向保守猜字而非提高 `p_copy`。

## 4. 结论
- **#094 50k 机制验证**：结构假设（`K=4` 零泄露纯语义槽 + 4 轮锚点回填 + 32-D 专名指针）已获压倒性实证成功（`33.8% -> 57.2%`、`RT 0.748 -> 0.864`、`Sem R@1 = 95.4%`）；但按严格 3 轴标准仍为 **NO-GO**（`NonStut 97.8% < 98%`、`Role-Swap` 错字、长度头未对球面收缩归一化、`EntityRecall` 仅 50%），需在 `Phase 4 v4.1` 先修复上述 3 个轻量结构项后，再上 1.6M Omni 正式训练。
