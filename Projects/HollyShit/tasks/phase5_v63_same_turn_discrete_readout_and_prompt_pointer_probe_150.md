---
id: phase5_v63_same_turn_discrete_readout_and_prompt_pointer_probe_150
title: Phase 5 v6.3 同轮难负例离散候选选择读出头与 Prompt 跨度指针闭环验证（纯 CPU 0-CU）
status: active
priority: high
tags:
- phase5_right_brain
- discrete_readout
- prompt_pointer
- cpu_0cu
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# Phase 5 v6.3 同轮难负例离散候选选择读出头与 Prompt 跨度指针闭环验证（纯 CPU 0-CU）

## 任务目标与背景
基于 #149 诊断结论（VERDICT_READOUT_BOTTLENECK：冻结 v6.3 h_t 在无泄露同轮 Macro 上含 78.1%/Hard80 82.0% 真实信号，而 #135 Arm 1 连续流+弱打分器单步丢掉 -30.9pp/-37.5pp 致闭环崩盘；且缺显式 Prompt 跨度指针），在纯 CPU (0 CU，绝不抢占 #148 MPS) 实现并闭环验证「同轮难负例 InfoNCE 离散候选选择读出头 + 显式 Prompt 跨度指针」：冻结 v6.3 主干不动，联合全局批内负例 + 同轮难负例（显式压制 u_prev/u_ctx 防复读）训练 Macro/Micro 双线性/MLP 读出头，并在真实逐拍闭环推演（把选中向量回喂 v6.3 GatedDeltaNet 更新 h_{t+1}，零 #098 GPU 解码直接映射真实文本）上对比 B1a / B2a / Ref_Arm1_C2a / Arm_D3（重排 Arm1 K=4）/ Arm_D1（直选 Train 库）/ Arm_D2（D1 + 校准 Prompt 跨度指针池），检验闭环 AnsEntRec / NovelAnsEntRec / AnsNumRec / CL_Trap / Top10Hub 与 #136 案例原文改善。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
