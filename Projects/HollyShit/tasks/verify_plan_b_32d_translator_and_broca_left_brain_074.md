---
id: verify_plan_b_32d_translator_and_broca_left_brain_074
title: 方案 B 可行性验证实验：纯 32 维 Translator 与重写版 P4 布洛卡序列流左脑
status: completed
priority: high
tags:
- plan-b
- phase4
- verification
- left-brain
session: conversation://8fab1fa1-2dc3-4ba7-bf11-56b9be189851
---

# 方案 B 可行性验证实验：纯 32 维 Translator 与重写版 P4 布洛卡序列流左脑

## 任务目标与背景
基于 P1 v2 (`charencoder_pt_v2_step_16000`) 执行方案 B 端到端可行性验证实验（不修改现有生产文件）：
1. **32 维纯输入翻译器 (`ContinuousToTextTranslator32D`)**：遵循 Graveyard #1（无偏中心残差锚点 + 邻域扰动）与 Graveyard #2（解耦 `valid_head` 截断），验证只读 32 维 `h_sub` 的字符精度与抗噪边界；
2. **重写版 P4 布洛卡序列流左脑 (`BrocaSequenceFlowLeftBrain`)**：以 `s_pool` / `z_god` 句级意图（AdaLN-Zero + 4 个意图记忆 token）与上文 1024 维 `h_tokens`（Cross-Attention）为双路条件，在逐维白化的纯 32 维 `h_sub` 空间执行 Rectified Flow 并行序列生成（零 992 维泄漏 #049、流内 32 维原型吸附 #047、深度卷积局部锁相防结巴 #036、独立 `ClauseLengthPredictor` + `valid_gate_head` 破除 32 字硬墙支持 `L=4..88` 变长生成）；
3. **未见验证集全面评测**：覆盖短子句 (`L<=32`)、超 32 字长句/代码 (`33<=L<=88`)、语义空腔扰动 (`alpha=0.85/0.70/0.55`) 与 L1 多场景语义头探针；
4. **独立 L4 Colab GPU 验证**（严格隔离，不触碰用户现有浏览器会话）。

参考知识库：`kb/049.md`、`kb/1024_d_cfm_vs_047.md`、`kb/next_clause_predictability_s_g_z_056.md`、`kb/graveyard/grave.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

1. **质量与实测验证（单测 + Colab L4 实证）**：
   - **本地单元测试（复用 `dev` 单次实测）**：`/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest dev_tests/test_plan_b_broca_left_brain.py -v` -> `Ran 4 tests in 2.508s — OK`（4/4 通过）。
   - **Colab L4 实机验证（`holly_planb_verify`，耗时 `820.0s`，退出码 `0`）**：
     - **Exp 1 (`ContinuousToTextTranslator32D`)**：未见 Val Clean Token Acc **`99.43%`**（Short `99.48%` / Long `99.39%` / Valid-PAD `100.00%`）；噪声 `sigma=0.20` 仍保持 **`99.42%`**。
     - **Exp 2 (`BrocaSequenceFlowLeftBrain`，5,198 Train / 800 Val)**：Long 组 **`93.6%`** 突破 32 字硬墙（`Short Len MAE = 1.93`），`NonStutterRate = 98.7%`；但 5.2k 小样本 98.5 轮背诵导致 Train 收敛（`aux_ce=0.0497`）而未见 Val `RoundTripCos s_pool = 0.530 raw / 0.338 wht`（`CharAcc = 11.90%`），精确定位全句一步并行流的 NAT 多模态相位撞车问题。
     - **Exp 3（语义空腔扰动 `alpha=1.00..0.55`）**：`RoundTripCos s_pool` 平滑过渡 `0.538 -> 0.454`，`NonStutterRate` 恒稳 `98.5%`。
     - **Exp 4（L1 多场景语义头探针）**：80 选 1 代码检索从基线 `7.5%` 跃升至 **`32.5%`**（仅靠 992-D 补空间达 **`31.2%`**，4.3× 提升）。
2. **产物与环境追踪**：
   - 新增独立脚本：[evals/verify_plan_b_broca_left_brain.py](file:///Users/kael/workbench/HollyShit/evals/verify_plan_b_broca_left_brain.py)、[dev_tests/test_plan_b_broca_left_brain.py](file:///Users/kael/workbench/HollyShit/dev_tests/test_plan_b_broca_left_brain.py)。
   - 新增知识库卡片：`kb/plan_b_32d_translator_and_broca_flow_verification_074.md`。
   - 临时 Colab 会话 `holly_planb_verify` 已执行 `colab stop` 安全销毁并经 `colab sessions` 核验下线，用户浏览器中的主训练会话 `gpu-l4-s-ass1a1-w8qi9e3j9lpr` 全程零触碰。
