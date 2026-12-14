---
id: explore_phase5_v6_reasoning_deltanet_104
title: Phase 5 v6 推理右脑（Gated DeltaNet vs 极简跨拍检索）本地受控四关对比验证实验
status: completed
priority: high
tags:
- phase5
- v6
- reasoning
- gated-deltanet
- mps
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6 推理右脑（Gated DeltaNet vs 极简跨拍检索）本地受控四关对比验证实验

## 任务目标与背景
设计并开展 Phase 5 v6 推理型纯 z_god 右脑（序列 Prefill + 规划期只读题干回看 + 自适应 0~N 拍 <think> 思考链）在本地 Mac MPS 的零 CU 受控三臂对比实验：
- Control: `v5_mamba_pooled`（现行单向量池化题干 + Mamba-1 基线）
- Arm A: `gated_deltanet_pure`（纯 Gated DeltaNet 矩阵联想状态机 + 只读题干海马体，100% 零 Transformer 自注意力）
- Arm B: `gated_deltanet_hybrid1`（Gated DeltaNet + 唯一 1 个共享跨拍自检索头，严格 <2% 参数对齐）
通过四道防作弊关卡（多实体抗干扰审题、多跳传递与状态覆写、自适应 0/N <think> 门控及 Causal Think Lift 消融、对接冻结 #098 1.6M 左脑明文解码对比）实测验证纯状态空间主干能否胜任多跳推理与忠实审题。
（并行红线：严禁修改 `model/phase4_v43_*`、`training/train_phase4_v43_*`、`training/core/*` 及 `model/phase5_v5_*`。）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（双轨实证）
- **单元测试（合并后终态）**：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` → `Ran 5 tests in 4.048s — OK` (`5/5 PASS`)。
- **Mac MPS 四门受控消融（900 步 / `d_model=256` / `train=1800, val=240`）**：
  - Control (`v5_mamba_pooled`, 15.23M, 583.36s): `loss_total=1.9407`, Gate 1 R@1 `23.3%` (`margin=-0.0351`), Gate 2A `45.0%`, Gate 2B `100.0%`, Gate 2 Closed-Loop `0.0%`.
  - **Arm A (`gated_deltanet_pure`, 17.14M, 580.54s, 0% self-attention)**: `loss_total=1.4173`, **Gate 1 R@1 `85.0%` (`+61.7 pp`, `margin=+0.0894`)**, Gate 2A `48.3%`, Gate 2B `100.0%`, Gate 2 Closed-Loop `0.0%`, Routing F1 `1.000`.
  - Arm B (`gated_deltanet_hybrid1`, 17.14M, 725.42s, param diff `0.006%`): `loss_total=1.5111`, Gate 1 R@1 `78.3%` (`margin=+0.0780`), Gate 2A `51.7%`, Gate 2B `100.0%`, Gate 2 Closed-Loop `6.2%` (`2A=12.5%`, `n=1/8`), Routing F1 `0.994`, Causal Lift `+6.2 pp`.
- **瓶颈定位**：
  1. Arm A 纯线性状态空间 + 逐拍因果预填充显著消除均值池化串台 (`23.3% -> 85.0%`)，且速度与 Gate 1 均优于 Arm B；Arm B 的闭环 `1/8` 领先属小样本统计波动。
  2. 两臂 `Gate 2A` 潜空间多跳仍停留在 `48.3%–51.7%`（负 margin），原因在于单 pass 因果预填充对先事实后提问的多跳链存在绑定盲区；
  3. 三臂 `loss_selector ≈ 1.175` 均未收敛，导致未见专名/数字未能写入 `A_active`，闭环 `#098` 解码出现数字漂移与专名失真（`G1 Hit%=0.0%`）。
- **知识库沉淀**：已写入 `kb/phase5_v6_reasoning_deltanet_exploration_104.md`。

### 2. 交付跟踪
- 新增本地文件（未提交，待用户决定下一步后提交）：
  - `model/phase5_v6_reasoning_deltanet.py`
  - `evals/verify_phase5_v6_reasoning_ablation.py`
  - `tests/test_phase5_v6_reasoning_deltanet.py`
- 原 `model/phase4_v43_*`、`training/train_phase4_v43_*`、`training/core/*` 与 `model/phase5_v5_*` 保持零改动。
