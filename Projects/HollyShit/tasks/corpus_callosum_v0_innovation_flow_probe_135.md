---
id: corpus_callosum_v0_innovation_flow_probe_135
title: Corpus Callosum v0 Innovation Flow 3-Arm Probe (0-CU MPS)
status: completed
priority: high
tags:
- corpus-callosum
- phase5
- flow-matching
- 0-cu-probe
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Corpus Callosum v0 Innovation Flow 3-Arm Probe (0-CU MPS)

## 任务目标与背景
0-CU local Apple Silicon MPS 3-arm controlled probe extracting flow matching out of frozen Phase 5 v6.3 10k GatedDeltaNet Right Brain into a standalone Corpus Callosum readout layer (`model/corpus_callosum_v1.py`, `CorpusCallosumReadoutV1`).

## Architecture & Experiment Arms
- **Frozen Backbone & Cached States**: Keep `checkpoints/p5_v63_a2_v46_10k/step_010000.safetensors` GatedDeltaNet recurrent inputs intact (avoiding OOD LayerNorm shift), amputate in-brain `macro_flow_head`, `micro_flow_head`, and `0.55` `prompt_pointer_head`, and cache `(s_t, u_ctx, u_prev, u_gt)` on local `4k` `reasoning_cot_v6_sample_4k.jsonl` (`3600` train / `400` val turns).
- **Arm 0 (`legacy_v63_no_ptr`)**: Reused `#131` S0 baseline (`wht_cos=0.403`, `CopyPrevTrap=30.2%`, `pair_cos=0.814`, `pred_par_E=0.324`, `orth_dir_cos=0.300`).
- **Arm 1 (`callosum_full_u_indep4`)**: Relocated Callosum head with `u_prev` physically removed from prior & `vel_net`, `K=4` independent EMA-WTA mode anchors (no shared regressed `mu_u`), full next-beat target `u_gt`.
- **Arm 2 (`callosum_delta_v0`)**: Relocated Callosum head with bounded soft carry-over background `b_t = alpha_t * u_prev + beta_t * C_ctx(s_t)` (`alpha_max=0.65`, `#114`-safe), innovation target `Delta_t = u_gt - sg(b_t)` decomposed polarly (`#038`), `K=4` independent WTA mode anchors + on-policy residual velocity matching (`#036`, zero linear bridge) with zero `u_prev` in `vel_net`, direct skip reconstruction `u_hat = Normalize(b_t + rho_hat * Delta_hat)` (`#091`-safe), and scheduled `u_prev` sphere perturbation (`#092` exposure-bias defense).

## Acceptance Gates (0-CU MPS + #131 S0 Harness + Closed-Loop #098/v4.6 Decode)
1. `CopyPrevTrap <= 15.0%` (vs `30.2%` legacy pure flow / `39.6%` with pointer).
2. `pred_par_E <= 0.22` (toward GT `0.135`) AND `orth_dir_cos >= 0.300` (proving genuine progression without `#114` fidelity collapse).
3. `K=4` branch diversity `pair_cos <= 0.60` (vs `0.814` collapse) with non-degraded Oracle best-of-4 `wht_cos`.
4. Real closed-loop multi-beat write-back rollout through frozen `#098 + v4.6` Left Brain on `#131` bilingual showcase + stratified Val prompts.

## Referenced KB Docs
- `kb/phase5_v63_s0_diagnostic_probes_131.md`
- `kb/graveyard/grave_hard_gs_deflation_and_rightside_rvq_collapse_114.md`
- `kb/graveyard/grave_holo_unfold_dpi_bottleneck_091.md`
- `kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证（Dual-Track Track 1 — 单测单次复用 + 本地 MPS 3 臂全量判决实测）
- **CPU 离线单测（直接复用 `dev` 沙盒单次执行实测证据）**：
  - 命令：`.venv/bin/python -m unittest -v tests/test_corpus_callosum_v0_task_135.py`
  - 结果：**`5/5` tests PASSED (`OK`, `0` failures, `0` errors) in `1.745s`**（验证 `vel_net` 与模式先验对 `u_prev` 物理零梯度隔离、软延续有界性与极坐标创新量重建 `< 1e-5`、`K=4` 独立锚点无共享 `mu_u`、`#131` MPS 安全 AST 静态审计、端到端 `--synthetic_tiny` 三臂流水线冒烟）。
- **Apple Silicon MPS 0-CU 三臂受控探针实测（`1815.3s`）**：
  - 命令：`.venv/bin/python experiments/phase5_v6_reasoning/corpus_callosum_v0_probe.py --device mps`
  - 状态缓存：`3,600` 训练会话（`micro=59,659, macro=8,952`）/ `400` 验证会话（`micro=2,674, macro=1,011`）。
  - **三臂核心实测对比**：
    - `Arm 0 (legacy_v63_no_ptr)`: micro `wht=0.668`, `trap=8.8%`, `pair_cos=0.820`, `par_E=0.223 (1.50x)`, `orth=0.617`, `OracleAcc=45.2%` | macro `wht=0.538, trap=41.6%` | `CL RT=0.812, SemR@1=62.5%, CL_Trap=64.5%`
    - `Arm 1 (callosum_full_u_indep4)`: micro `wht=0.621`, `trap=26.9%`, **`pair_cos=0.233`**, `par_E=0.277 (1.86x)`, `orth=0.563`, **`OracleAcc=71.3%`** | macro `wht=0.432, trap=39.4%` | `CL RT=0.779, SemR@1=56.2%, CL_Trap=77.7%` (**1/4 Gates: Gate 3 PASS**)
    - `Arm 2 (callosum_delta_v0)`: micro `wht=0.466`, `trap=59.3%`, **`pair_cos=0.267`**, `par_E=0.265 (1.78x)`, `orth=0.384`, `OracleAcc=62.6%` | macro `wht=0.400, trap=66.3%` | `CL RT=0.758, SemR@1=31.2%, CL_Trap=82.3%` (**1/4 Gates: Gate 3 PASS**)
  - **科学止损结论（NO-GO in old `P1 v3` space）**：
    1. **证伪**：在旧 `P1 v3` 字袋 `z_god` + 冻结 `v6.3` 上，显式加回 `alpha * u_prev` 软延续跳连的创新量流头（Arm 2）反而变成强复读磁铁（`trap 8.8% -> 59.3%`, `CL_Trap 82.3%`），且即使物理切断 `vel_net` 的 `u_prev` 并彻底解开 4 分支坍缩（Arm 1, `pair_cos=0.233`），闭环仍停留在 `CL_Trap=77.7%` 与同类关键词汤。
    2. **可复用收获**：`K=4` 独立 EMA-WTA 模式锚点 + 对比打分器彻底解决了 `#131` S0-3 分支坍缩（`pair_cos 0.820 -> 0.233`, `OracleAcc 45.2% -> 71.3%`），可在升级到结构化命题 `z_god`（Epic `#129`）后直接复用。

### 2. 交付与环境流向（Dual-Track Track 2）
- 产出代码与测试：`model/corpus_callosum_v1.py`、`experiments/phase5_v6_reasoning/corpus_callosum_v0_probe.py`、`tests/test_corpus_callosum_v0.py`
- 实测报告：`experiments/phase5_v6_reasoning/results/corpus_callosum_v0_135/{callosum_v0_report.md, callosum_v0_report.json}`（权重已隔离于 gitignore 的 `checkpoints/corpus_callosum_v0_135/`）
- 墓地知识沉淀：`kb/graveyard/grave_corpus_callosum_v0_frozen_p1v3_135.md`（同步索引至 `kb/graveyard/grave.md`）
- 当前状态：`in_review`（待公主复盘确认止损结论及下一步归档/推进方向）。

## 交付闭环（2026-12-31）
- **Commit**: `4725669` `feat(phase5-callosum): add corpus callosum v0 3-arm innovation-flow falsification probe with K=4 independent-anchor readout (#135)` — 5 files, +4424（`model/corpus_callosum_v1.py`、`experiments/phase5_v6_reasoning/corpus_callosum_v0_probe.py`、`tests/test_corpus_callosum_v0.py`、`results/corpus_callosum_v0_135/callosum_v0_report.{md,json}`）。
- **Push**: `origin/main` `8ecac37..4725669`（github.com/catclever/HollyShit）。`checkpoints/corpus_callosum_v0_135/` 保持 gitignore 未提交。
- **单测**: 复用 dev 证据 `5/5 PASS (1.745s)`，未重跑（Single-Run 规则）。

## 结论修正（2026-12-31）
- 原结论“旧 P1 v3 z_god 解码即关键词汤 / z_god 本身是瓶颈”属过度归因：`#098` 对真实 GT z_god 解码 `RT 0.979 / Sem R@1 98.7%`。
- 修正为：关键词汤来自**预测向量落在真实句子流形之外的空白区域**（`top1_wht 0.47–0.67`，`#099` manifold-NN `0.778`），字符袋几何中两句之间的插值读出为两句词的混合。
- 墓地记录 `kb/graveyard/grave_corpus_callosum_v0_frozen_p1v3_135.md` 已重写并追加 SUPERSEDES 坑点。
- 待定后续（未开卡，等用户决定）：0-CU 诊断 C1 GT 天花板 / C2 真实句子最近邻吸附 / C3 吸附距离。
