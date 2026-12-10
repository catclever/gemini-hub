---
id: slot2_slot3_parallel_dynamic_active_ortho_048
title: Slot 2 × Slot 3 共享层并行干净读出与运行时动态按需正交（345×345 A/B 实测）
status: completed
priority: high
tags:
- slot2
- slot3
- cohab
- dynamic-ortho
- architecture
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

## 背景与动机
#047 在 345×345 双槽合居实测中暴露：Slot 3 (`ValueTree v2`) 扩量至 29 枝后，运行时本身是按需稀疏激活（Top-2 触发，占 0~8 维），但 `#044` 的离线静态全量并集正交（`extract_slot3_layer_basis` + `orthogonalize_slot2_bank_against_slot3`）把全部 29 枝（含 27 个休眠分枝）的 `V_steer`/`V_suppress`/`Tap A` 一次性静态拍扁成 118 维大矩阵，导致共享层 `L20/L22` 上 Slot 2 被永久截肢 40.8%（`min_retained_norm=0.5924`）。

本任务（已通过 `kb_audit` 零冲突校验）不裁剪 Slot 3 的 29 枝表达力，而是将共享层合居机制升级为 **并行干净读出（#025 规范）+ 运行时动态按需正交（Dynamic Active-Only Orthogonalization）**，并在现有 `345×345` 资产上与 `#047` 静态 118 维正交做同场 A/B 对比。

## 核心改动清单
1. **`orrery/slot2_slot3_cohab.py`**：
   - 扩展 `compose_decoupled_multi_slot_hooks(...)` 新增可选参数 `parallel_clean_readout: bool = False`、`dynamic_ortho_mode: Optional[str] = None`（支持 `None` / `"active_delta"`）、`dynamic_ortho_audit_by_layer: Optional[Dict[int, List[Dict[str, float]]]] = None`，保持默认完全向后兼容。
   - 共享层（同时挂载 `slot2` 与 `slot3`）：`slot2_fn(h_in)` 与 `slot3_fn(h_in)` 并行从同一份干净 `h_in` 读出增量 `d2`/`d3`；在 `"active_delta"` 模式下逐 token 仅对 `||d3|| > 1e-7` 的活跃位置将 `d2` 动态正交投影到 `d3` 的正交补空间（休眠与 spliced 位置 `d2_perp == d2` 100% 保留原范数，`d2==0 & d3==0` 位精确返回 `h_in` 保证 `spliced_delta == 0.0`），合流后统一走 `_apply_joint_ceiling_and_audit`（MLX + NumPy 双路径数值一致 `< 1e-5`）。
   - 新增 `summarize_dynamic_ortho_audit(...)` 汇总动态正交保留范数（`mean/min_retained_norm`）、`max_cos_before/after` 与 `active_s3_frac`。
   - `stage_compile` 保存未静态正交的原版 `mc_rf_L15_20_22_foil_bal`（`0.14/0.16/0.16, beta_neg=0.35`）与低剂量对照 `mc_rf_L15_20_22_foil_low`（`0.10/0.12/0.12, beta_neg=0.35`），全部复用现有激活缓存，零额外前向。
   - `build_cohab_experiment_specs()` 新增 3 组动态按需正交配置：
     1. `cohab_dyn_ortho_L15_20_22_rf_foil__inv_win_s3_075`（同剂同配置直面 `#047` 静态 118 维正交 A/B）
     2. `cohab_dyn_ortho_L15_20_22_rf_foil_low__inv_win_s3_075`（100% 范数恢复后的剂量校准对照）
     3. `cohab_dyn_ortho_L15_20_22_rf_foil_low__inv_win`（`s3=1.0` 满血 Slot 3 稳定性验证）
   - `stage_audit` / `run_decoupled_whitebox_invariance_audit` / `stage_eval_cohab` / `stage_report` 透传 `parallel_clean_readout` 与 `dynamic_ortho_mode`（包含 WMT21 评测与缓存键校验），并输出动态正交遥测。
2. **`orrery/tests/test_slot2_slot3_cohab.py`**：
   - 补齐 MLX/NumPy 双路径单测：并行干净读出零门控串扰、休眠时 100% 保留 `d2`、活跃时精确正交 `|cos(d2_perp, d3)| < 1e-5` 且高保留范数、chunked prefill 不变性 `<= 1e-5`、spliced token 精确 `0.0` 增量、joint norm cap 生效及新实验配置与报告回归。
3. **345×345 同场 A/B 实测**：
   - 复用 `#047` 激活与 Slot 3 `v2` 29 枝资产，在 `vault/sightings/slot2_slot3_cohab_345x345/` 增量编译、白盒审计、生成评测并用 `gemini-4-hydrogen --double-blind-swap` 裁判，与 `#047` 静态 118 维正交及 Hard-Sep 对比。

## 验收标准
- `orrery/tests/test_slot2_slot3_cohab.py` + `orrery/tests/test_architecture_dag.py` 全部通过（0 `RuntimeWarning`）。
- 白盒审计：`chunked_prefill_max_diff <= 1e-5`、`spliced_span_delta == 0.0`、`joint_cap_pass == True`、`dynamic_ortho_max_cos_after <= 1e-5`。
- 345×345 全栈同场 A/B 实测出表：量化对比动态按需正交 vs 静态 118 维正交的保留范数、All/BCD 对齐率、首句翻转、cap、WMT21、rep4 与双盲胜率。

## 验证结论（#048 双轨验收）
### 1. 质量验证（代码 + 单测 + 白盒 + 345×345 盲评）
- **核心改动**：`orrery/slot2_slot3_cohab.py`、`orrery/tests/test_slot2_slot3_cohab.py`（未改动 `slot2_cognition.py` / `value_tree_sweep.py`，保留 100% 向后兼容）。
- **单测实证（单次全量真机 Metal GPU）**：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -c '...pytest...'` -> **`35 passed in 4.23s`**（0 skipped，0 warnings，含 MLX vs NumPy 真机数值一致测试）。
- **白盒不变性（`composed_dyn_ortho`）**：`chunked_prefill_max_diff = 7.63e-06 (<= 1e-5)`、`spliced_span_delta = 0.0`、`joint_cap_pass = True`、`dynamic_ortho_pass = True`。
- **345×345 全栈同场 A/B 实测（`Qwen/Qwen3-8B` 8.500 bpw MLX + `gemini-4-hydrogen` 双向换位盲评，`vault/sightings/slot2_slot3_cohab_345x345/cohab_decoupling_summary.md`）**：
  - `cohab_dyn_ortho_L15_20_22_rf_foil_low__inv_win_s3_075`（推荐冠军）：`dyn_ret_mean=0.9369 / min=0.7869`（相对 `#047` 静态 118 维 `0.5924` 大幅恢复，休眠态 100%）、`cos_after=1.74e-07`、`All=0.3750 (9/24)`、`BCD=0.3333`、`scene=0.50`、`gripe=0.33`、`direct=0.67`、`Int=1.12`、`Coh=1.04`、`cap=0.29`、`WMT21=1.0141`、`rep4=0.0194`、`story_tech 0/3`；双盲三杀 `vs Base 66.7%/4.2% (Coh 83.3%/0%)`、`vs #043 37.5%/12.5%`、`vs #041 41.7%/20.8% (BCD 38.9%/22.2%)`。
  - `cohab_dyn_ortho_L15_20_22_rf_foil__inv_win_s3_075`（同剂对照）：`All=0.3750`、`WMT21=1.0214`、`rep4=0.0289`、`vs Base 75.0%/8.3%`（证实 93.7% 范数恢复后无需再过量补偿到 `0.14/0.16/0.16`）。
  - `cohab_dyn_ortho_L15_20_22_rf_foil_low__inv_win`（`s3=1.0` 满血）：`All=0.3750`、`BCD=0.3333`、`WMT21=1.0151`、`rep4=0.0234`（较 `hard_sep s3=1.0` `0.0734` 压低 3.1×）、`vs Base 83.3%/8.3%`（20/24 历史新高）。

### 2. 交付痕迹
- 报告产物：`vault/sightings/slot2_slot3_cohab_345x345/cohab_decoupling_summary.md` & `cohab_decoupling_report.json`
- 知识沉淀：`~/.gemini/Projects/invoker/kb/slot2_slot3_parallel_dynamic_active_ortho_findings.md`
- 源码状态：`orrery/slot2_slot3_cohab.py`、`orrery/tests/test_slot2_slot3_cohab.py` 已合入工作区（备份 `.bak.py` 暂留待用户验收后清理并提交 Git；`dev` 子代理保活待命）。

## 提交与结项记录
- Git Commit: `6f67953` (`feat(orrery): add shared-layer parallel clean readout & runtime dynamic active-only ortho (#048)`)
- 已清理 `.bak.py` 临时备份文件与 `dev` 子代理。
