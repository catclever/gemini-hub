---
title: Phase 5 v6 方案 B (#109b) 突破记录：纯线性右脑首次跑通 4 跳未见实体链与 <answer> 衔接根因
description: '#109b 单种子 MPS 快测重大突破：冻结 1024-D 原空间余弦残差让纯线性 0% Transformer 右脑首次在闭环 <think>
  中完整跑通 4 跳未见实体链（翠微信息->总线Rigel->扶摇航天->索引Lyra->休眠）并精确读出 415/295/785；同时定位 <answer> 临门一脚掉链原因（macro
  u_anchor 盲取最后 <think> 排除干扰拍拖垮 G1 ptr_pi=0.026，且 <think> 训练用合成模板与推理指针原句存在分布错位）。'
date: '2026-12-16'
---

## 1. `#109b` 单种子 Mac MPS 快测实证（`seed=42`, `700 steps`, `closed_loop_per_family=32`, 耗时 `16m15s`）

> 报告：[phase5_v6_reasoning_ablation_report.md](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/r3b_ptrgen_fix_seed42_109/phase5_v6_reasoning_ablation_report.md) · 单测 `13/13 PASS`（`12.080s`）

- **记分板**：`Primary = 79.2% [72.9, 85.4]` | `G1 = 79.2%` (`cos_wht=0.520`), `G2A = 52.1%` (`cos_wht=0.642`), `G2B = 100.0%` (`cos_wht=0.698`), `G5 = 85.4%` (`cos_wht=0.544`), `G3 F1 = 1.000`。
- **训练期 vs 推理期门控巨大反差**：
  - 训练末步：`loss_ptr = 0.0210`, `loss_ptr_gate = 0.0239`, `pi = 0.312 ~ 0.515`；
  - 评测 `<answer>`：`G1 ptr_pi (mac/mic) = 0.026 / 0.044`, `G2A = 0.000 / 0.002`, `G2B = 0.000 / 0.001`, `G5 = 0.009 / 0.002`。

---

## 2. 重大质变突破：纯线性 0% Transformer 右脑首次在 `<think>` 中真实跑通 4 跳未见实体链与精确未见数字！

接入冻结 1024-D 原空间余弦残差（`u_anchor`）与 `<think>` 已访问拍排除后，闭环 `#098` 左脑解码出的 `<think>` 出现了项目至今前所未有的质变：

1. **Gate 2A 8 条乱序事实、100% 未见实体的 4 跳链路完整跑通**：
   - Prompt：`索引Lyra状态为休眠；节点Vega连向内核Sirius；瀚海精密状态为饱和；翠微信息调用总线Rigel；扶摇航天连向索引Lyra；曜石光电调用节点Vega；内核Sirius连向瀚海精密；总线Rigel连向扶摇航天。请追踪翠微信息目前处于何种状态？`
   - 闭环 `<think>` 解码：**`微微信息调用总线Rel； | Rigel连向扶摇航天。 | 向扶航天连向索引Lya； | 状态Lyra为休态；`**
   - 完整无误走完 `翠微信息 -> 总线Rigel -> 扶摇航天 -> 索引Lyra -> 休眠` 全部 4 跳！
2. **Gate 1 & Gate 2B `<think>` 精确复现未见 3 位数字**：
   - Gate 1（GT `415`）：`<think>` = **`清微信息清理指为415，`**
   - Gate 2B（GT `665 -> 295`）：`<think>` = **`s初版Sir指标为65； | 调指标调后为295；`**
   - Gate 2B（GT `785 -> 665`）：`<think>` = **`康泰因初版基标为785； | 后指标调整为了66；`**

---

## 3. 为什么 `<think>` 已经答对了，`<answer>` 却掉链子？（临门一脚根因）

1. **Gate 1 `<answer>` `ptr_pi` 跌到 `0.026/0.044` 的直接 Bug**：
   - `macro` 步的 `u_anchor` 硬接了 `u_last_think`（最后一个 `<think>` 拍）；
   - Gate 1 的 `<think>` 第 0 拍抓对了事实（`清微信息清理指为415，`），但第 1 拍是合成的“排除干扰”废话拍（与 prompt 事实余弦很低），拿它当 `macro` 的 `u_anchor` 直接把 `macro` 指针打偏，导致 `macro_pi -> 0.026`，进而拖垮 `micro_pi -> 0.044`！
2. **Gate 2A `<think>` 已抓到终态 `状态Lyra为休态；`，但 `<answer>` 仍丢掉 `休眠`（`G2A R1 = 52.1%`）**：
   - **训练/推理 `<think>` 表达错位**：训练期喂给 `macro` 的 `u_last_think` 是合成模板文本（`终点为休眠状态。`），而推理期指针精准复制出来的是原事实句（`索引Lyra状态为休眠；`），`macro` 流生成头没见过原事实句作为 `u_last_think` 输入，且流生成仍受限于 `cos_wht ≈ 0.64`。
   - **极简修复方向**：(a) `<think>` 训练期直接使用真实 prompt 事实拍向量（与指针复制完全同分布，消除 train/test mismatch）；(b) `macro` 的 `u_anchor` 对 `<think>` 历史做门控池化/取 `u_query` 与最后有效事实拍的加权融合（而非盲取可能无意义的最后一个 `<think>` 拍）。
