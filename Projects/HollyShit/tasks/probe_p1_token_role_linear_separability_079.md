---
id: probe_p1_token_role_linear_separability_079
title: 冻结 P1 1024维字向量语义角色线性探针诊断（跨句式泛化）
status: completed
priority: medium
tags:
- phase1
- diagnostic
- role-probe
session: 6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a
---

# 冻结 P1 1024维字向量语义角色线性探针诊断（跨句式泛化）

## 任务目标与背景
目标：在冻结 P1 v2 (`p1_step16000_compact.pt`) 逐层逐字隐状态 (`L0..L6` 1024-D、`L6_perp` 992-D、`L6_sub` 32-D) 上运行跨句式语义角色线性探针，检验“谁是施事 / 谁是受事”究竟以极小线性子空间形式存在还是原本就不存在。

设计：
- 词表严格隔离（Train/Test 名词与动词零重叠，均不在 `#076` 枢纽动词表 `追/绝杀/借给/递给` 内，每个名词作为施事和受事频率平衡）；句子覆盖 SVO（含状语前缀变化）、把字句、被字句、以及无“被”字宾语前置句 OSV；全字符经 CharTokenizer 校验无 `<UNK>` / 字节拆分错位。
- 用 L2 正则 LogisticRegression（内部交叉验证选 C，StandardScaler 仅在训练集拟合）在未见名词与动词上评估 5 个切分：
  1) Split 1a: Train SVO+BA -> Test BEI（零样本被动迁移，位置捷径应崩溃）
  2) Split 1b: Train SVO+BEI -> Test BA
  3) Split 1c: Train BA+BEI -> Test SVO
  4) Split 2: All-3 同构未见词汇
  5) Split 3: Fronted OSV 零样本迁移
- 基线对照：L0（无上下文）、pos_only（位置/相对动词距离特征）、neighbor_lex（左右 2 字特征）。

产出：`brain/6e45ffe9-.../scratch/role_linear_probe_079/{probe_079.py,dataset_079.json,report_079.json,report_079.md}`，不改任何仓库代码。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量验证：运行 `/Users/kael/workbench/HollyShit/.venv/bin/python /Users/kael/.gemini/antigravity/brain/6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a/scratch/role_linear_probe_079/probe_079.py`（CPU 9.38s，exit 0）。断言全部通过：Train 100 / Test 80 三元组词汇字符零重叠、名词施受完全对称、1-char=1-token 无 `<UNK>`、`L0` 全切分 Acc=`[0.500, 0.500]`、`max|L6 - encode_tokens|=0.00e+00`、`||W h_perp||_max=2.27e-07`。
- 关键数值（未见名词与动词）：
  - 同构式 `Split 2`：`L4=0.781/0.856`、`L6=0.683/0.768`、`L6_sub=0.752/0.832` vs `pos_only=0.667`、`neighbor_lex=1.000`。
  - 跨句式 `Split 1a (SVO+BA->BEI)`：`L6=0.212/0.136`、`L6_perp=0.237/0.138`、`L1..L5=0.131..0.287` vs `pos_only=0.000`。
  - `Split 1b (SVO+BEI->BA)`：`L6=0.400/0.303`、`L1..L5=0.331..0.381`。
  - `Split 1c (BA+BEI->SVO)`：`L6=0.481/0.476`、`L6_perp=0.463/0.502`。
  - `Split 3 (All3->OSV)`：`L6=0.500/0.514`、`L6_perp=0.487/0.529`（最高 `L4=0.544/0.534`）。
- 结论：P1 `L0..L6` / `L6_perp` / `L6_sub` 均不存在跨句式泛化的线性施事/受事表示，Split 2 分数由位置与邻字捷径解释；结论已记入 `kb/p1_token_role_linear_probe_079.md`。
- 交付：纯诊断，未修改任何仓库代码。
