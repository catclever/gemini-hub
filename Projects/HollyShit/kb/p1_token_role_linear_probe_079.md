---
title: '#079 冻结 P1 1024 维字向量语义角色线性探针：只存在表层位置/邻字线索，抽象角色信息不存在'
description: '#079 cross-construction linear probe across frozen P1 v2 step_16000
  L0..L6 (1024-D), L6_perp (992-D), and L6_sub (32-D) vs pos_only & neighbor_lex baselines
  on strictly unseen nouns/verbs (zero overlap, balanced Agent/Patient). While in-construction
  Split 2 reaches 0.781 (L4) / 0.683 (L6) via surface position and neighbor cues (neighbor_lex=1.000,
  L6_sub=0.752), cross-construction transfer fails everywhere: Split 1a (SVO+BA->BEI)
  inverts to 0.212 Acc / 0.136 AUC (L6) and 0.131-0.287 (L1-L5); Split 1b (SVO+BEI->BA)
  inverts to 0.331-0.400; Split 1c (BA+BEI->SVO) drops to chance 0.481 (L6); fronted
  OSV (Split 3) is chance 0.500 (L6, best L4=0.544). Confirms abstract semantic role
  does NOT exist linearly in P1 token representations at any layer; frozen-backbone
  pooling upgrades alone cannot solve roles.'
date: '2026-11-22'
---

# #079 冻结 P1 1024 维字向量语义角色线性探针诊断

> 脚本与报告：`brain/6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a/scratch/role_linear_probe_079/`（`probe_079.py` / `dataset_079.json` / `report_079.md` / `report_079.json`）。CPU 9.38s，零训练编码器。

## 实验设计与校准
- 权重：`p1_step16000_compact.pt`（6 层 RoPE，`L0`..`L6` 1024-D、`L6_perp` 992-D、`L6_sub` 32-D）。校验 `max|L6 - encode_tokens|=0.00`，`||W h_perp||max=2.27e-07`。
- 数据集：Train 100 三元组（25 名词、20 动词），Test 80 三元组（20 未见名词、16 未见动词，字词均零重叠、不含 `#076` 枢纽动词）；含 SVO / 把 / 被 / OSV 四构式共 720 句、1440 跨度；每个名词施事/受事次数严格相等，全字符 1-to-1 对齐。
- 探针：L2 正则 `LogisticRegression`（仅训练集拟合同构 `GroupKFold` 选 C + `StandardScaler`），对比 `pos_only` 与 `neighbor_lex` 两个表层基线。

## 关键结果（未见名词与动词的 Test Acc / ROC-AUC）
| 空间 | 1a (`SVO+BA->BEI`) | 1b (`SVO+BEI->BA`) | 1c (`BA+BEI->SVO`) | 2 (`All3->All3`) | 3 (`All3->OSV`) |
|---|---:|---:|---:|---:|---:|
| `L0` (无上下文) | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 | 0.500 / 0.500 |
| `L3` | 0.188 / 0.111 | 0.356 / 0.286 | 0.562 / 0.593 | 0.762 / 0.903 | 0.512 / 0.496 |
| `L4` | 0.212 / 0.096 | 0.362 / 0.319 | 0.550 / 0.562 | **0.781** / 0.856 | 0.544 / 0.534 |
| `L6` (1024-D 终态) | **0.212 / 0.136** | 0.400 / 0.303 | 0.481 / 0.476 | 0.683 / 0.768 | **0.500 / 0.514** |
| `L6_perp` (992-D) | 0.237 / 0.138 | 0.375 / 0.311 | 0.463 / 0.502 | 0.690 / 0.753 | 0.487 / 0.529 |
| `L6_sub` (32-D) | 0.469 / 0.509 | 0.556 / 0.562 | 0.312 / 0.152 | 0.752 / 0.832 | 0.438 / 0.338 |
| `pos_only` | 0.000 / 0.000 | 0.000 / 0.000 | 0.500 / 1.000 | 0.667 / 0.767 | 0.500 / 0.500 |
| `neighbor_lex` | 0.500 / 0.000 | 0.500 / 0.000 | 0.375 / 0.750 | 1.000 / 1.000 | 0.500 / 0.500 |

## 结论（一锤定音）
1. **P1 1024 维字向量里原本就不存在抽象的“施事/受事”线性表示**——不仅在最终输出 `L6` 上不存在，在中间任何一层（`L1..L5`）和 `992-D` / `32-D` 上也都不存在。
2. 同构式未见词汇（Split 2）能拿到 0.68–0.78 准确率，靠的是 **位置与左右邻字表层模式**（`neighbor_lex` 本身就能拿 1.000，`L6_sub` 32 维字形空间也拿 0.752）：只要见到「被」或靠左就能猜中，和 #077 的角色漂移结论互证。
3. 一旦跨句式考察（1a 主动+把训、被字句考，`L6=0.212`；1c `BA+BEI->SVO` 当训练集首词位置平衡时，`L6=0.481`；3 无「被」宾语前置 `L6=0.500`），所有网络层均发生与位置基线同方向的反翻或跌回瞎猜。
4. **架构推论**：指望在不重训主干的前提下“换个聪明的池化器从 P1 1024 维里读出角色”是不可能的——主干本身没有产生该信号，必须通过改变主干的训练目标/数据来学出来。
