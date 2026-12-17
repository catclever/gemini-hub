---
id: verify_phase5_v6_local_tangent_and_rollout_predictor_ablation_113
title: Phase 5 v6 右脑局部去基座切向残差与训练期多步滚动前瞻头 MPS 受控验毒
status: completed
priority: high
tags:
- phase5_v6
- ablation
- tangent_residual
- roll_jepa
- mps
session: conversation://84f10a5c-726a-4e91-91d8-bee629d08b2c
---

# Phase 5 v6 右脑局部去基座切向残差与训练期多步滚动前瞻头 MPS 受控验毒

## 任务目标与背景
在 Phase 5 v6 纯线性右脑 (`model/phase5_v6_reasoning_deltanet.py`) 上以可开关插件形式实现两项受控微创机制，并在本地 Mac MPS (`experiments/phase5_v6_reasoning/verify_reasoning_ablation.py`) 与 `#109b`/`#111` 基线 (`gated_deltanet_ptrgen`, `pure_scalar_gate=True`) 做受控消融验毒（暂不动 `training/train_phase5_v6_reasoning_cuda.py`，待实测正收益后再合入 `#111`）：
1. 局部去基座切向残差 (`use_local_tangent_residual: bool = False`)：在 `LatentPromptPointerHeadV6` 中，基于当前回合只读 Prompt 有效 `[FACT]` 槽（回退 `p_mask`）计算零参数局部话题质心 `u_locus`，在 FP32 下提取正交切向增量 `u_j^perp` 与 `u_anc^perp`，叠加可学习逐级零初始化标量 `anchor_tan_scale` 乘切向余弦残差至 `raw_fact_logits`。严守 `#039`（零自生成拍）、`#040`（严格排列不变、零 `pos_emb`）、`#109`（零 `1024->256` 实体过拟合投影）。
2. 训练期多步切向滚动前瞻头 (`use_future_roll_predictor: bool = False`, `future_roll_horizon: int = 3`, `w_future_roll: float = 0.15`)：新增 `RolloutFuturePredictorV6`（2~3 层轻量 MLP + `MPSafeLayerNorm` + `_fp32_guard`），仅在 `compute_loss` 中从每个有效节拍隐状态（覆盖 `<think>` 跨入 `<answer>` 边界及 `<answer>` 内部微拍）沿 $S^{1023}$ 球面切向 `spherical_tangent_advance` 连滚 `H` 步，计算未来真值拍余弦 + 批内 InfoNCE 辅助损失（严守 `#036` 禁欧氏线性桥）；在 `export_phase5_v6_safetensors` 导出推理权重时彻底剥离 `future_roll_predictor.*` 并置 `use_future_roll_predictor=False`，实现推理期零参数零延迟。
3. 在 `experiments/phase5_v6_reasoning/verify_reasoning_ablation.py` 新增受控消融臂：`gated_deltanet_ptrgen_tan`、`gated_deltanet_ptrgen_roll`、`gated_deltanet_ptrgen_tan_roll`（与 `gated_deltanet_ptrgen` 同开启 `pure_scalar_gate=True` 公平对照），补充 `tests/test_phase5_v6_reasoning_deltanet.py` 单元测试（含排列不变性、零初始化等价性、导出剥离校验与 MPS 反向安全）。
参考知识库：`~/.gemini/Projects/HollyShit/kb/phase5_v6_scheme_b_109b_multihop_breakthrough.md`, `~/.gemini/Projects/HollyShit/kb/phase5_v6_scheme_b_ptrgen_ablation_109.md`, `~/.gemini/Projects/HollyShit/kb/phase5_v5_pure_zgod_right_brain_exploration_099.md`, `~/.gemini/Projects/HollyShit/kb/pytorch_amp_fp16_and_mps_layernorm_gotchas.md`, `~/.gemini/Projects/HollyShit/kb/graveyard/grave.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验证（单测 + Mac MPS 4 臂受控消融）**：
   - 规范单测：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` -> **`20/20 PASS` (`16.718s`)**（覆盖 16 项回归 + 4 项新增：零初始化等价 `<1e-6`、3 级 `anchor_tan_scale` 首步非零有限梯度、单事实/同事实零 NaN、`#040` 排列不变 `<1e-5`、$S^{1023}$ 单位模长滚动、跨 `<think>->answer` 骨干梯度、`.safetensors` 剥离 `future_roll_predictor.*` 且推理 `max_abs_diff == 0.0`）。
   - Mac MPS 4 臂受控验毒（`steps=700`, `seed=42`, `data_seed=42`, `--pure_scalar_gate`, `--w_future_roll 0.15`, `--future_roll_horizon 3`, `--closed_loop_per_family 16`, 耗时 `54m44s`）：
     - `gated_deltanet_ptrgen`（基线）：Primary **`70.1% [63.2, 77.8]`** | G1 `39.6%` (`0.572`) | G2A `45.8%` (`0.654`) | G2B `100.0%` (`0.746`) | G5 `64.6%` (`0.585`) | Sel `top1=70.1%`
     - `gated_deltanet_ptrgen_tan`：Primary `68.8% [61.1, 75.7]` | G1 `43.8%` (`0.575`) | G2A `45.8%` (`0.657`) | G2B `100.0%` (`0.745`) | G5 `60.4%` (`0.581`) | Sel `top1=68.0%`
     - `gated_deltanet_ptrgen_roll`：Primary `68.1% [61.1, 75.0]` | G1 `47.9%` (`0.585`) | G2A `41.7%` (`0.652`) | G2B `100.0%` (`0.751`) | G5 `62.5%` (`0.594`) | Sel `top1=72.7%`
     - `gated_deltanet_ptrgen_tan_roll`：Primary `68.8% [61.1, 76.4]` | G1 `39.6%` (`0.567`) | G2A `47.9%` (`0.653`) | G2B `97.9%` (`0.665`, `-0.081`) | G5 `60.4%` (`0.582`) | Sel `top1=72.7%`
   - **裁决**：统计 `tie`（**NO-GO 合入 `#111` 70M 正式训练**）；结论已沉淀至 `kb/phase5_v6_tan_roll_ablation_113.md`。
2. **交付与工作区状态**：
   - 未触碰 `training/train_phase5_v6_reasoning_cuda.py`；新增插件在 `model/phase5_v6_reasoning_deltanet.py` 中默认关闭（`False`，向后 100% 兼容）；已清理 `.bak.py` 临时备份，等待用户确认保留默认关闭的可选插件或回退后关单。

### 最终处置与闭环
- 按用户拍板（只保留实验产物），已执行 `git checkout -- model/phase5_v6_reasoning_deltanet.py experiments/phase5_v6_reasoning/verify_reasoning_ablation.py tests/test_phase5_v6_reasoning_deltanet.py` 彻底还原 3 个代码文件至纯净 `#111` 基线；
- 完整保留 `experiments/phase5_v6_reasoning/results/r4_tan_roll_ablation_113/` 实测报告与知识库记录 `kb/phase5_v6_tan_roll_ablation_113.md`，任务验收关单。
