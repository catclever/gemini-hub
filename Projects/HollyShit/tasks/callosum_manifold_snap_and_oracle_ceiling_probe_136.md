---
id: callosum_manifold_snap_and_oracle_ceiling_probe_136
title: 路线 A 0-CU 诊断探针：闭环真值天花板 (C1)、离流形/黑洞体检 (C3) 与 Arm 1 流形吸附闭环实测 (C2)
status: completed
priority: high
tags:
- phase5
- corpus-callosum
- diagnostic
- zero-cu
- mps
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 路线 A 0-CU 诊断探针：闭环真值天花板 (C1)、离流形/黑洞体检 (C3) 与 Arm 1 流形吸附闭环实测 (C2)

## 任务目标与背景
Route A 0-CU local MPS off-manifold vs representation diagnostic probe reusing cached callosum_v0_states_cache.pt (59,659 Train micro / 8,952 Train macro real P1 v3 z_god vectors; 2,674 Val micro / 1,011 Val macro; 16 held-out bilingual Val prompts + 6 curated showcase prompts) and #135 Arm 1 checkpoints (callosum_full_u_indep4_{micro,macro}.pt) over frozen P1 v3 + frozen v6.3 10k + frozen #098/v4.6 Left Brain. Controls: (C1) Oracle GT ceiling through exact closed-loop Left-Brain harness under C1a Full-1024 vs C1b Coarse-128 (disable_pointer=True); (C3) Off-Manifold NN distance & #114 hubness collapse audit (Val GT vs Arm 0 vs Arm 1 K=4 against disjoint Train bank in both Principal-128 and Full-1024); (C2) Closed-loop Manifold-Snap rollout of Arm 1 K=4 (C2-NoTrunc, C2a Hard Train-1NN via Principal-128 query -> Full-1024 real vector, C2b Turn-Augmented + per-turn Tabu 1NN, C2c Geodesic Pull tau=0.70). Outputs callosum_manifold_snap_report.{md,json} with 4-way decision gate. Referenced KB: kb/graveyard/grave_corpus_callosum_v0_frozen_p1v3_135.md, kb/phase5_v63_s0_diagnostic_probes_131.md, kb/phase5_v62_progression_collapse_114.md, kb/route_a_a05_v6_coarse_calibration_116.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（2026-12-31，0.00 CU 本地 MPS）
- **质量与功能验证（单测单次执行复用 dev 证据）**:
  - 命令：`.venv/bin/python -m py_compile experiments/phase5_v6_reasoning/callosum_manifold_snap_probe_task_136.py tests/test_callosum_manifold_snap_probe_task_136.py && HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_callosum_manifold_snap_probe_task_136.py -v`
  - 结果：**`5/5 PASS (OK)` in `1.700s`**（含 `--synthetic_tiny` 全链路冒烟与 MPS 安全 AST 检查），合并后未重复重跑。
- **全量 MPS 实测证据（`task-5600`，`1201.9s` / `20m5s`，exit code `0`）**:
  - 命令：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python experiments/phase5_v6_reasoning/callosum_manifold_snap_probe.py --device mps`
  - `C1a_gt_full1024`：`Val RT=0.935`, `SemR@1=100.0%`, `EntRec=58.0%`（中文真值完全通顺；`C1b` `k=128` 截断掉至 `RT=0.823`；英文 `v4.6` 真值已有语序错乱）。
  - `C3`：`Arm 1 p128 nn_cos128=0.745`（与 `val_gt 0.747` 持平），`Top10Hub=3.1% / UniqueRatio=74.1%`（无 `#114` 坍缩），但吸附后与真值余弦反跌 `wht 0.620 -> 0.478`。
  - `C2`：`CL RT` 从 `0.794 (C2_NoTrunc)` 飙升至 `0.923 (C2a) / 0.925 (C2b) / 0.909 (C2c)`，中文词汤立刻变为通顺人话，但 `CL SemR@1` 从 `62.5%` 跌至 `37.5%`（`C2c 50.0%`），`CL_Trap` 仍 `73.2%–80.0%`——实证冻结 `v6.3` 右脑只学到粗主题邻域、未学到精准推理与内容推进。
- **交付状态**：
  - 产物已合入本地工作区：`experiments/phase5_v6_reasoning/callosum_manifold_snap_probe.py`、`tests/test_callosum_manifold_snap_probe.py`、`experiments/phase5_v6_reasoning/results/callosum_manifold_snap_136/callosum_manifold_snap_report.{md,json}`；知识库已同步 `kb/callosum_manifold_snap_and_oracle_ceiling_136.md`。等待用户审阅决定是否提交推送及下一步方向。

## 交付闭环（2026-12-31）
- **Commit**: `33ea701` `feat(phase5-callosum): add manifold-snap and oracle-ceiling closed-loop diagnostic probe (#136)` — 4 files, +4837（`experiments/phase5_v6_reasoning/callosum_manifold_snap_probe.py`、`tests/test_callosum_manifold_snap_probe.py`、`results/callosum_manifold_snap_136/callosum_manifold_snap_report.{md,json}`）。
- **Push**: `origin/main` `4725669..33ea701`（github.com/catclever/HollyShit）。未提交任何 checkpoint/缓存；工作区既有的无关未跟踪目录 `code_anchor/` 未动。
- **用户结论**：右脑在连续 z_god 空间学不到精准内容推进属预期内，不单独开卡深挖。
