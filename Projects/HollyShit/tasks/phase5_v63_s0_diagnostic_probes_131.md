---
id: phase5_v63_s0_diagnostic_probes_131
title: Phase 5 v6.3 S0 0-CU 判决探针：指针消融 / 均值解码 / K=4 分支多样性 / 正交推进分解
status: completed
priority: high
tags:
- phase5
- v6.3
- probe
- mps
- 0-cu
- diagnostics
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6.3 S0 0-CU 判决探针：指针消融 / 均值解码 / K=4 分支多样性 / 正交推进分解

## 任务目标与背景
0-CU local Apple Silicon MPS falsification probe suite (S0) on #121 Phase 5 v6.3 step_010000 + #128 v4.6 bilingual cartridge + frozen #098 Left Brain, designed to separate pointer-copy hijacking, conditional-mean averaging collapse, K=4 mode-query branch diversity, and parallel-vs-orthogonal new-info progression before deciding between S1 head fix vs direct #129 structured z_god.

Sub-probes:
- S0-1: Pointer-copy ablation on step_010000 (copy_snap_threshold=0.55 baseline vs 0.80 vs 1.01 blend-only vs pi=0 pure flow) on Val slice + all 6 bilingual showcase prompts.
- S0-2: Real next-beat conditional-mean decode test (M in {1,2,4,8} valid continuations, curated bilingual prompts + corpus-mined nearest-context groups) decoded via frozen #098 + v4.6 at k=128/1024.
- S0-3: K=4 ModeQuerySubspaceGeodesicHeadV5 branch collapse & diversity audit (pairwise cos, anchor tether cos(u_k, mu_u), CopyPrevTrap per branch, energy scorer accuracy, and decoding all 4 branches of the 6 showcase prompts).
- S0-4: Orthogonal progression decomposition (fraction of micro_wht=0.361 from span(u_ctx, u_prev) vs genuine orthogonal new-info delta_perp).

Key KB references: kb/phase5_v63_a2_v46_10k_graduation_121.md, kb/phase4_v46_cartridge_6k_t4_graduation_128.md, kb/route_a_a05_v6_coarse_calibration_116.md, kb/phase5_v62_progression_collapse_114.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证：
  - 单元测试（复用 `dev` 沙盒 CPU 实测）：`.venv/bin/python -m unittest -v tests/test_s0_diagnostic_probe.py` (**6/6 PASS**, `1.067s`) + `tests/test_phase5_v63_v46_bridge.py` (**4/4 PASS**, `0.321s`)，合计 **10/10 PASS**（含 AST 防 `non_blocking=True`/`index_copy_` 回退检查、3D/4D scatter 精确等价测试、MPS 安全 `safetensors`+`bf16` 加载测试及 4 探针端到端烟测）。
  - 真实 Apple Silicon MPS 0-CU 全量实测：`.venv/bin/python experiments/phase5_v6_reasoning/s0_diagnostic_probe.py --probes all --device mps`（`675.0s`，exit code `0`，完整复现 Colab L4 `#121` 指标 `wht=0.372 / trap=39.6% / CL RT=0.897 / EntRec=46.2%`）：
    - **S0-1**：`baseline_v63 (0.55)` `wht=0.372 / trap=39.6% / snap=35.4%` → `no_ptr (pi=0)` `wht=0.403 / trap=30.2%`（指针拖累 +9.4pp 陷阱，但关掉指针后纯流仍是关键词汤）。
    - **S0-2**：语料真实邻域 `M=1→8` `pre_norm 1.000→0.554`、`MeanTrap 0%→27.3%`、`PrmOvl 30.0%→48.1%`；精选双语 4 域真实答案求均直接解出与 `v6.3` 同款关键词汤。
    - **S0-3**：`micro pair_cos=0.814 / tether=0.811`（24 个展示分支 0/24 含正确答案）；重大意外发现 `AncTrap(mu_u)=9.1%` 经流与 `EnergyScorer` 后暴涨 3.5 倍至 `E_top1 Trap=31.5%`（`OracleAcc=32.6%`）。
    - **S0-4**：GT `gt_par_E=0.135`，而 `mu_u=0.224`、`u_energy_top1=0.324`（2.40×）、`u_fused=0.385`（2.85×）；纯流正交新信息 `orth_dir_cos=0.300`（micro）/ `0.401`（macro）。
- 交付与归档追踪：
  - 新增探针与测试：`experiments/phase5_v6_reasoning/s0_diagnostic_probe.py`、`tests/test_s0_diagnostic_probe.py`；报告落盘 `experiments/phase5_v6_reasoning/results/s0_diagnostic_probe_131/s0_report.{md,json}`。
  - 附带修复两处 MPS 真实 Bug：`model/phase4_v46_cartridge_left_brain.py`（`safetensors` CPU 加载 + `bf16` 转型）、`training/train_phase5_v6_reasoning_cuda.py` & `model/phase5_v6_reasoning_deltanet.py`（MPS `non_blocking=True + index_copy_` 静默只写第 0 行竞态）。
  - KB 已归档：`kb/phase5_v63_s0_diagnostic_probes_131.md`。

## 结论更正（2026-12-29）
- S0-3 初版把复读陷阱放大归因于 `EnergyScorer`，有误。逐分支数据：micro 锚点 `mu_u` 9.1% → 4 条分支平均 31.3% → 打分器 top1 31.5%；macro 21.2% → 47.0% → 42.4%（打分器反而略降）。放大器是**以 `u_prev` 为条件的 geodesic flow 展开本身**，打分器只是在已被拉偏的分支里近似随机地挑（OracleAcc 32.6%）。
- S0-2 补充说明：英文稀有实体在 M=1 单句时就已解码不全，英文词汤有一部分来自左脑保真度，不全是均值。
- KB `kb/phase5_v63_s0_diagnostic_probes_131.md` 已改写为修正版。

- Git 提交与推送闭环：`8fe8210` (`feat(phase5-v63): add S0 0-CU diagnostic probe suite and fix MPS safetensors/scatter bugs (#131)`), pushed to `origin/main`。
