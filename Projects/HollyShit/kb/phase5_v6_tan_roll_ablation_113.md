---
title: 'Phase 5 v6 局部去基座切向残差与训练期多步前瞻头 MPS 4 臂验毒结论 (#113 — NO-GO 进 #111)'
description: 'Phase 5 v6 Mac MPS 4-arm controlled ablation (#113, seed=42, 700 steps,
  pure_scalar_gate=True) testing open_solved_jepa-inspired local tangent residual
  (_tan) and Roll-JEPA-inspired training-only 3-step spherical rollout predictor (_roll):
  20/20 unit tests PASS, but MPS ablation resulted in statistical tie (NO-GO for #111
  70M production) — baseline gated_deltanet_ptrgen led Primary mean at 70.1% [63.2,
  77.8] vs _tan 68.8%, _roll 68.1%, _tan_roll 68.8% (with _tan_roll degrading G2B
  cos_wht 0.746->0.665). Keep #111 70M pure baseline untouched.'
date: '2026-12-17'
---

# Phase 5 v6 右脑「局部去基座切向残差 (`_tan`)」与「训练期 3 步切向滚动前瞻头 (`_roll`)」Mac MPS 4 臂受控验毒结论 (#113)

> 关联任务：`verify_phase5_v6_local_tangent_and_rollout_predictor_ablation_113`（`#113`）  
> 实测报告：[phase5_v6_reasoning_ablation_report.md](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/r4_tan_roll_ablation_113/phase5_v6_reasoning_ablation_report.md) · [phase5_v6_reasoning_ablation_report.json](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/r4_tan_roll_ablation_113/phase5_v6_reasoning_ablation_report.json)  
> 单元测试：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` **`20/20 PASS`**（`16.718s`）

---

## 1. 实验设计（对齐 `#111` 标量门控底座，零 CU 本地 Mac MPS 验毒）

在不动 `training/train_phase5_v6_reasoning_cuda.py` 及任何上游冻结权重的前提下，于 `model/phase5_v6_reasoning_deltanet.py` 以默认关闭的可开关插件实现两项受 `open_solved_jepa` 与 `Roll-JEPA` 启发的机制，并在统一设定下完成 4 臂完整因子对照（`device=mps`, `steps=700`, `seed=42`, `data_seed=42`, `pure_scalar_gate=True`, `w_future_roll=0.15`, `future_roll_horizon=3`, `closed_loop_per_family=16`, 耗时 `54m44s`）：

1. **`gated_deltanet_ptrgen`（Control）**：`#111` 标量门控基线（`use_local_tangent_residual=False, use_future_roll_predictor=False`）。
2. **`gated_deltanet_ptrgen_tan`**：仅开启 `LatentPromptPointerHeadV6` 零参数局部话题去质心切向残差（零初始化逐级标量门控 `anchor_tan_scale`，`+3` 参数，严格 `#039`/`#040` 排列不变）。
3. **`gated_deltanet_ptrgen_roll`**：仅开启训练期专用 `RolloutFuturePredictorV6`（`+998k` 训练参数，沿 $S^{1023}$ 切空间连滚 3 拍 + 批内 InfoNCE，导出 `.safetensors` 时彻底剥离，部署参数 `18,077,973` 与基线 0 差）。
4. **`gated_deltanet_ptrgen_tan_roll`**：两项同时开启。

---

## 2. 定量对比记分板（严格未见实体验证集 `240` 条，白化空间 `95% CI`）

| 实验臂 | 训练 / 部署参数 | **Primary R@1 (wht)** | G1 R@1 (`cos_wht`) | G2A R@1 (`cos_wht`) | G2B R@1 (`cos_wht`) | G5 R@1 (`cos_wht`) | Selector `top1` / `A_cov` | G1 闭环 Hit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`gated_deltanet_ptrgen` (基线)** | `18.08M / 18.08M` | **`70.1% [63.2, 77.8]`** | `39.6%` (`0.572`) | `45.8%` (`0.654`) | `100.0%` (`0.746`) | **`64.6%`** (`0.585`) | `70.1%` / `94.6%` | `0.0%` |
| `gated_deltanet_ptrgen_tan` | `18.08M / 18.08M` | `68.8% [61.1, 75.7]` | `43.8%` (`0.575`) | `45.8%` (`0.657`) | `100.0%` (`0.745`) | `60.4%` (`0.581`) | `68.0%` / `94.8%` | `6.2%` |
| `gated_deltanet_ptrgen_roll` | `19.08M / 18.08M` | `68.1% [61.1, 75.0]` | **`47.9%`** (`0.585`) | `41.7%` (`0.652`) | `100.0%` (**`0.751`**) | `62.5%` (**`0.594`**) | **`72.7%`** / **`94.9%`** | `6.2%` |
| `gated_deltanet_ptrgen_tan_roll` | `19.08M / 18.08M` | `68.8% [61.1, 76.4]` | `39.6%` (`0.567`) | **`47.9%`** (`0.653`) | **`97.9%` (`0.665`, -0.081)** | `60.4%` (`0.582`) | `72.7%` / `94.9%` | `6.2%` |

- **自动裁决**：**`tie`（NO-GO 合入 `#111` 70M 正式训练）**——4 臂 Primary 95% CI 完全重叠，且基线 `gated_deltanet_ptrgen` 均值最高（`70.1%`），按纯度优先原则保留原 `#111` 基线。

---

## 3. 核心机理结论（为何不合入 `#111`）

1. **`_tan`（局部去基座切向残差）在我们的白化 `z_god` 上属于冗余叠加且在低事实数场景有副作用**：
   - `PureZGodWhitenerV5` 已完成全局去均值白化，冻结 1024-D 原空间余弦残差（`#109b`）本身不存在 `SigLIP` 95% 静态名词能量垄断问题；
   - 在 Gate 2B 这类仅 3 句事实、且前两句共享核心实体的场景中，减去局部均值会削弱共同实体主干，叠加 `_roll` 后导致 Gate 2B `cos_wht` 显著回落（`0.746 -> 0.665`）。
2. **`_roll`（训练期 3 步切向滚动前瞻）存在微弱局部信号，但未突破主瓶颈且轻微分散单步微拍梯度**：
   - 单开 `_roll` 让 Selector `top1`（`70.1% -> 72.7%`）、Gate 1 R@1（`39.6% -> 47.9%`）和 Gate 2B/5 `cos_wht` 有轻微抬升；
   - 但 `0.15 * loss_froll` 分散了单步 `micro` 梯度（末步 `micro` loss `0.5327 -> 0.5680`），导致 Gate 2A 多跳略降（`45.8% -> 41.7%`）；当前小规模验毒的真正瓶颈仍是 `#109d` 确认的 40 实体合成集泛化天花板与未见实体门控 `pi` 偏低（`~0.20 / 0.10`）。
3. **正式建议**：**`#111` 70M 云端正式训练保持纯净 `gated_deltanet_ptrgen`（`pure_scalar_gate=True`, `use_local_tangent_residual=False, use_future_roll_predictor=False`）直接开跑**；待 1.6M 全量语料训通后，如未来在长链 CoT 上发现多跳前瞻不足，再考虑以更低权重（如 `w_future_roll <= 0.05`）二阶段微调 `_roll`。
