---
id: build_phase4_v44_coarse_utils_and_gta_cache_117
title: 'Route A Stage A1-Prep: Phase 4 v4.4 Coarse Utils & Real v6 GTA Cache Builder'
status: completed
priority: high
tags:
- phase4-v44
- route-a
- a1-prep
- gta-cache
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Route A Stage A1-Prep: Phase 4 v4.4 Coarse Utils & Real v6 GTA Cache Builder

## 任务目标与背景
Route A Stage A1-Prep (Phase 4 v4.4 Coarse-Conditional Left Brain): build shared coarse-subspace/degradation/GTA-shard utilities (`training/phase4_v44_coarse_utils.py`) and Colab L4 GTA cache builder (`training/cache_phase4_v44_gta_cuda.py`) plus CPU unit tests (`tests/test_phase4_v44_gta_cache.py`):
1. `phase4_v44_coarse_utils.py`:
   - Pure linear FP64 CPU SVD `PrincipalSubspaceBasis` (`mu_sub`, `V_all`, `evr_cumsum`, save/load `pca_basis_v44.pt` & `.safetensors` key bundle `pca.mu_sub / pca.V_all`, `project`, `lift`, `truncate_and_lift` via exact `g_mean / g_std` & `phys_radius = sqrt(1024)`).
   - Calibrated structured degradation helper `apply_calibrated_coarse_degradation(z_wht, z_prompt_mean_wht, basis, k, ...)` matching `#116` real v6 error geometry: NO origin shrinkage (unit-radius preserved on lift); SLERP pull toward turn prompt-mean (`w_pm in [0.05, 0.35]`) + spherical tangential noise in `R^k` targeting `Cos@k in [0.45, 0.88]`.
   - Compact FP16 GTA shard writer/reader (`GTAShardDataset`) storing `(prompt_text, spoken_prefix, target_beat_text, gt_z_wht_fp16, v6_pred_z_wht_fp16, z_macro_wht_fp16, beat_idx, ptr_pi, cos128)` with strict `Cos@128 >= 0.45` anti-collapse filter.
2. `cache_phase4_v44_gta_cuda.py`:
   - Loads frozen P1 v3 + `#098` `g_mean / g_std` + real v6 checkpoint (`step-12500` on Colab, `step-7000` in local smoke) with exact `0.0` whitener check.
   - Fits `pca_basis_v44.pt` on `32,768` Val-1000-deduped training beats from `omni_knowledge_corpus.jsonl` + `corpus_planb_50k.jsonl`.
   - Runs canonical v6 Teacher-Forced `v6_tf_fused` pass (reusing `#116` `v6_calibration_helpers.py` logic) on target turns (`~65k` on Colab -> `~200-250k` beats), filters by `Cos@128 >= 0.45`, writes resumable FP16 shards (`gta_shard_XXXX.pt`) + manifest, AND builds the held-out `val_gta_eval_pack.pt` (240 clean zero-chained Val turns with `gt`, `v6_tf_fused`, `v6_pred_macro_fused`, `prompt_mean`, `ptr_pi`).

Relevant KB docs:
- kb/route_a_a05_v6_coarse_calibration_116.md
- kb/route_a_a0_coarse_rank_and_soft_gs_probe_115.md
- kb/phase4_v43_simplex_1p6m_graduation_098.md
- kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

1. **质量与功能验证**
   - 单测（复用 dev 实测，合并后不重跑）：`/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest tests/test_phase4_v44_gta_cache_task_117.py -v` -> `5/5 PASS (OK in 8.672s)`；merger 转正后 `py_compile` 3 文件 exit 0，`grep _task_117` 0 残留。
   - 关键实测：真实 `#098` `.safetensors` `strict=True` 热启动位级通过；`v6` 与 `#098` `whitener` 误差 `0.00e+00`；CPU `--smoke` 双次跑通创建与幂等断点续跑（`mtime_ns` 未改），`Cos@128 >= 0.45` 过滤保留 `21/22` 拍（`95.5%`），`val_gta_eval_pack.pt` 生成正常（`mean_cos128_tf_fused=0.7110`）。
2. **交付与环境流向**
   - 代码已转正落地（本地未提交）：`training/phase4_v44_coarse_utils.py`、`training/cache_phase4_v44_gta_cuda.py`、`tests/test_phase4_v44_gta_cache.py`。
