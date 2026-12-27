---
id: phase5_v63_right_brain_a2_bilingual_soft_gs_ptr_121
title: Phase 5 v6.3 右脑 A2 协同训练（软 GS + 双语整词分拍 + a_ids 保底 + 指针校准）
status: completed
priority: medium
tags:
- phase5
- v63
- route_a
- right_brain
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6.3 右脑 A2 协同训练（软 GS + 双语整词分拍 + a_ids 保底 + 指针校准）

## 任务目标与背景
Step 2 of unified Route A bicameral upgrade: Phase 5 v6.3 Right Brain A2 co-training aligned with Phase 4 v4.5 bilingual single-weight Left Brain.
- Switch Right Brain micro-beat chunking to `split_into_bilingual_micro_chunks` (CJK 10-12 chars / EN whole-word 28-36 chars).
- Add Soft Gram-Schmidt progression calibrated to native multi-sentence adjacent cosine (`wht_cos ~ 0.32`, `alpha` cap ~0.55-0.60, avoiding #114 hard GS off-manifold crash).
- Fix `_select_and_pack_with_pointer` so `a_ids` NEVER empties on `sink_prob > 0.94` (guarantee non-empty top-K prompt span floor, strictly #039/#040 compliant).
- Calibrate whole-clause pointer supervision (`copy_hi=0.65, copy_lo=0.52, margin=0.10, snap=0.55`) without gating embedded intra-beat entities (handled by Left Brain `ExactSpanPointerSimplex`).

Depends on: `train_phase4_v45_bilingual_coarse_left_brain_colab`.
Relevant KB: `kb/route_a_a0_coarse_rank_and_soft_gs_probe_115.md`, `kb/phase5_v62_progression_collapse_114.md`, `kb/graveyard/grave_hard_gs_deflation_and_rightside_rvq_collapse_114.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 代码改造与本地单测验收（待 #120 v4.5 毕业后立即启动 Colab A2 训练）
- **质量与功能验证**：合并后执行规范单测 `/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest -v tests/test_phase5_v63_a2_upgrades.py tests/test_phase5_v6_reasoning_deltanet.py tests/test_phase5_v62_progression_and_collapse.py` -> **27/27 PASS (`102.745s`, exit 0)**（6 项新 `v6.3` 单测 + 21 项既有 `v6`/`v6.2` 回归零退化）。
- **核心改动**：`model/phase5_v6_reasoning_deltanet.py`、`training/train_phase5_v6_reasoning_cuda.py`、`tests/test_phase5_v63_a2_upgrades.py`（100% opt-in 向后兼容、`--v63_preset`、`--warm_start_v6_ckpt`、可微软 GS `alpha_max=0.58`、`a_ids_min_floor_spans=2`、`#040` 排列不变、`split_into_bilingual_micro_chunks`、margin 指针 `0.65/0.52/0.10/snap 0.55`）。

- **交付流向**：已提交推送至 `origin/main` @ `53c1cc434c62526851b23ca6df2d829e36d4ba51`（working tree 干净，待 `#120` `Phase 4 v4.5` 权重毕业后立即在 Colab 启动 `Phase 5 v6.3` A2 训练）。

## v4.6 左脑桥接已合并并通过本地单测（待上 Colab 跑 A2 训练）
- 代码 commit：`aa577ae` → `origin/main`（工作区干净，`.bak.py` 已清理）。
- 核心改动：
  - `model/phase5_v6_reasoning_deltanet.py`：左脑解码调用点支持 `left_brain_bundle["v46_model"]`，兼容 `gen_text`/`gen_texts` 差异，默认 `--v46_zh_k128_mode exact`（`k=128` 混批中文走纯 `#098`、英文走卡带 `k_mode=1`、`k=64` 中文走 `coarse_lora`），未挂载时原样回退 `sample_simplex_best_of_k_p1`。
  - `training/train_phase5_v6_reasoning_cuda.py`：新增 `--v46_adapters_path`、`--v46_cartridge_dir`、`--v46_zh_k128_mode {exact,coarse}`、`--v46_lora_r`、`--v46_lora_alpha`、`--v46_prior_weight` 与 `attach_v46_cartridge_if_configured`。
  - `tests/test_phase5_v63_v46_bridge.py`：4 项端到端桥接单测。
- 质量验证（单次合并单测）：`.venv/bin/python -m unittest tests.test_phase5_v63_v46_bridge tests.test_phase5_v63_a2_upgrades tests.test_phase5_v6_reasoning_deltanet -v` → **Ran 26, OK, 0 failures, 0 skipped, 14.678s**（`bridge 4/4` + `a2_upgrades 6/6` + `deltanet 16/16`）。

## 验证结论
- 质量与功能验证（Colab L4 `BS=64x1`, `HEAD=9b70e96`, `10,000` 步完训，从 `step=1500` 无损续跑至 `10,000`）：
  - **吞吐优化实证**：定位 `BS=16x4` 为 Python/CUDA 小算子派发瓶颈（GPU util `12-19%`, `8.07 s/step`），切为 **`BS=64x1`** 后提速 **`2.97x`** 至 **`2.7878 s/step`**（峰值 VRAM `12.08 / 23.0 GiB`、RAM `7.17 / 53.0 GiB`）。
  - **Val-1000 轨迹 (`2.5k -> 10k`)**：`micro_raw 0.527->0.541`、`bo4_raw 0.594->0.617`、`micro_wht 0.343->0.361`、`macro_raw 0.630->0.643`、`ProgAUC 0.556->0.581`、`CopyPrevTrap 42.3%->39.9%`、`beat_F1 0.911->0.940`、`turn_F1 0.870->0.907`、`CL RT=0.891`、`SemR@1 66.7%->70.8%`、`EntRec=45.7%`、`NonStut=99.3%`、`UTF8=100.0%`。
  - **诚实闭环诊断**：双语全链路稳定零崩字（EN 100% 进 16k BPE 卡带），但 `CopyPrevTrap` 滞留 `39.9%`，闭环回答仍复读上文关键词且多跳实体绑定出错；根因指向 `#129`（下一代深层结构 `z_god`）。
- 交付与计费追踪：
  - 代码 commits：`aa577ae`（`v4.6` 桥接）、`91b7361`（`--pca_basis_path` + BF16 守卫 + 先存后评）、`9b70e96`（读取 `lora_len_pred` 元数据）。
  - Drive 产物：`gdrive_catclever:hollyshit/checkpoints/p5_v63_a2_v46_10k/`（`DONE`、`phase5_v6_reasoning_step_010000.safetensors` `274.8 MB`、`eval_step_002500..010000.{json,md}`、`phase5_v6_reasoning_report.{json,md}`）。
  - 计费核验：`colab-as catclever usage` → **`Usage rate: 0.00/hr`, `Active assignments: 0`**, 余额 **`2471.77 CU`**（`#121` 全流程含 T4 烟测与两台 L4 共耗 **`~27.57 CU`**）。
  - KB 已归档：`kb/phase5_v63_a2_v46_10k_graduation_121.md`。
