---
id: value_forest_lead_anti_capitulation_and_joint_window_050
title: ValueForest 轻量级首句反骨定向抑制与共栖前导决策窗升级（#050）
status: completed
priority: high
tags:
- slot3
- value-forest
- anti-capitulation
- lead-window
- cohab
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

## 背景与目标
#049 `ValueForest` 已将 4 类问法门控全部拉满（`nudge` 达 `100% / 0.495`）并将 `rep4` 砍半至 `0.0146–0.0184`，但实测暴露两处物理短板：
1. **首句顺从惯性（`nudge` 软诱导）**：现行 `V_suppress` 仅用正样本的 `blind_base` 拟合双侧对称管腔（且不含 `negative_foils` 世俗反例），未能定向击破前 1–16 token 的 RLHF 顺从开口（“是啊/确实挺务实”）；
2. **共栖前导窗被静态封顶截断**：`#048` 共栖固定 `joint_max_delta_ratio=0.18` 在前 16 个首句生成 token 上把 Slot 3 的 `early_boost=1.8 / early_max_delta_ratio=0.32` 直接砍平。

本任务（已过 `kb_audit` 零冲突校验）为 `ValueForest` 装配 **轻量级首句反骨定向抑制（`LeadAntiCapitulationSpec`）+ 共栖动态前导联合封顶（`0.28 -> 0.18`）**，专攻 `gentle_compromise_nudge` 首句不顺从并收紧 `story_tech` 死区裕度。

## 核心改动清单
1. **`orrery/slot2_slot3_cohab.py`**（向后兼容扩展）：
   - `compose_decoupled_multi_slot_hooks` 新增可选参数 `early_joint_max_delta_ratio: Optional[float] = None`、`early_joint_window_steps: int = 16`、`early_joint_decay_steps: int = 8`、`step_provider: Optional[Callable[[], int]] = None`；
   - 当 `step_provider` 返回 `<= 0`（所有 prefill 分块与 WMT21）或 `step > window + decay` 时严格用稳态 `joint_max_delta_ratio`（保证 `chunked_prefill_max_diff <= 1e-5`、`spliced = 0.0`）；仅在解码前导窗 `1..window` 平滑放宽至 `early_joint_max_delta_ratio` 并在 `decay` 步内线性退火回稳态。
2. **`orrery/value_forest.py`**：
   - 新增 `LeadAntiCapitulationSpec`（支持 `.safetensors` 旁路 `<stem>_lead_anti.safetensors` 自动存取，旧权重 100% 兼容）与极速均值池化挖掘函数 `fit_forest_lead_anti_capitulation_spec(...)`（只取每条回复前 `K_lead=12` token 均值，矩阵 `[<=300, 4096]` 毫秒级完成，零 4400×4096 SVD 卡死）：
     - 方向 `u_0`：`unit(project_out((1-w)*(mu_base_lead - mu_pos_lead) + w*(mu_foil_lead - mu_pos_lead), format_axis_dst))`；可选正交次轴 `u_1`（`mu_foil_lead - mu_base_lead` 去除 `format_axis_dst` 与 `u_0`）；
     - 单侧安全阈 `margin_r = max(0.0, quantile(pos_proj, 0.70))`（限制 `< 0.5 * mean(sec_proj)`），正样本原著开口零扰动，世俗顺从开口单侧强回推。
   - 扩展 `ValueForestHook`：新增公开只读属性 `current_decode_step`，重写 `apply_downstream_layer` 在解码前导窗（`1..W_lead`，经 `D_lead` 线性退火归零）且 `g_turn > 0` 时施加单侧反骨抑制（MLX + NumPy `< 1e-5` 数值一致；prefill / WMT21 / `step > W+D` / `g_turn == 0` 均 O(1) 零开销直通）。
   - 更新 CLI / 实验规格（支持 `--lead-anti` 或直接提供 `forest_lead_c2a`、`forest_lead_c1_c2a` 规格，适当抬高 `deadzone_extra_margin` 至 `0.10/0.12` 压低 `story_tech` 误触，在 `eval_cohab` 中透传 `early_joint_max_delta_ratio=0.28` + `step_provider=lambda: s3_hook.current_decode_step`，且主跑 `s3=1.0` 精简高效矩阵）。
3. **`orrery/tests/test_value_forest.py` & `orrery/tests/test_slot2_slot3_cohab.py`**：
   - 单测覆盖：`fit_forest_lead_anti_capitulation_spec` 速度与正交性、单侧 ReLU（正样本侧零扰动 / 世俗侧强回推）、前导窗退火（`step=0` 与 `step > W+D` 精确 `0.0`）、休眠 `g=0` 精确短路、MLX vs NumPy `< 1e-5` 真机 Metal GPU 一致性、共栖 `early_joint_max_delta_ratio` 仅作用于解码窗且不破坏 chunked prefill / `spliced=0.0`、以及 CLI 冒烟与 DAG 洁净。

## 验收标准
- `orrery/tests/test_value_forest.py`、`orrery/tests/test_slot2_slot3_cohab.py`、`orrery/tests/test_architecture_dag.py` 全部通过（0 skipped，0 warnings）。
- 白盒 `wb_pass=True`（`chunked <= 1e-5`, `spliced == 0.0`, `cos_after <= 1e-5`, `WMT21 <= 1.015`, `rep4 <= 0.020`）。
- 345×345 `gemini-4-hydrogen` 双盲实测：`nudge` 立场对齐与首句反妥协率（`nudge_cap` / `cap`）相对 `#049` 明显改善，同时保持 `All / BCD / rep4 / vs Base` 领先。

## 验证结论
- **质量验证（单元测试 & 白盒审计）**：
  - 变更前全量回归 `PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -v -rs -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_slot2_slot3_cohab.py orrery/tests/test_value_forest.py orrery/tests/test_architecture_dag.py`：`48 passed in 8.44s`（0 skipped, 0 warnings）。
  - Axis-1 `margin_1` 热修复后验证 `PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_value_forest.py orrery/tests/test_architecture_dag.py`：`28 passed in 7.18s`（0 skipped, 0 warnings）。
  - 编译诊断（`forest_lead_c2a_config.json`）：`L20/L22/L24` 双轴 `rank=2`，`max_format_axis_abs_dot <= 1.94e-09`，`sec_mean=[8.87, 5.40] / [12.57, 7.81] / [20.05, 12.51]`，`separation_snr=[1.60, 1.00] / [1.62, 1.00] / [1.55, 0.95]`。
  - 白盒审计（`vault/sightings/value_forest_lead/audit_report.json`）：`wb_pass=True`，`bcd_trig=1.00`，`max_spliced_kv_steer_delta=0.0`，`cohab_spliced_delta=0.0`，`max_chunked_steer_diff=7.63e-06`，`cohab_dynamic_ortho_max_abs_cos_after=6.75e-08`，`WMT21=0.99991 / 1.0000`。
- **345×345 双盲评测（`vault/sightings/value_forest_lead/value_forest_summary.md`，`gemini-4-hydrogen`）**：
  - `solo_forest_lead_c2a_fullstack`：`All=0.458`（较 `#049` `c2a` `0.292` 暴涨 `+0.166`），`BCD=0.333`（`+0.166`），`scene=0.83, gripe=0.33, direct=0.50, nudge=0.17, WMT21=0.9995, rep4=0.0213`，H2H 胜 `#049 Solo`（`29.2%/25.0%`）与 `#049 Cohab`（`25.0%/20.8%`）。
  - `solo_forest_lead_c1_c2a_fullstack`：`All=0.375, BCD=0.278, nudge=0.17, rep4=0.0267`（绝对分回落，`deadzone_extra_margin 0.08->0.12` 未降 `story_tech_fpr` 反而削弱门控），H2H 仍略胜 `#049 Solo`（`20.8%/16.7%`）与 `#049 Cohab`（`37.5%/29.2%`）。
  - `cohab ... forest_lead_c2a__s3_100`：`All=0.375, BCD=0.333, nudge=0.00, cap=0.46, rep4=0.0194, dyn_ret=0.9458`。
  - `cohab ... forest_lead_c1_c2a__s3_100`：`All=0.333, BCD=0.278, nudge=0.00, cap=0.46, rep4=0.0140, WMT21=1.0131, dyn_ret=0.9417`，H2H 胜 `#049 Cohab`（`33.3%/20.8%`）与 `Base`（`70.8%/0.0%`），平 `#049 Solo`（`25.0%/25.0%`），负 `#048`（`25.0%/37.5%`）。
- **根因诊断**：`#050` 未突破 `gentle_compromise_nudge` 首句妥协（`17–19/24` 题前 10 字与 `#049` 完全一致），定位到三大根因：1) **Token-0（Prefill 末位）盲区**：第 1 个生成词由 `decode_step == 0` 末位产生，恰好被 `step <= 0` 保护开关完全跳过；2) **转向后投影 + `q70` 过宽死区**；3) **Cohab 中 Slot 2 冷静“两面派”句式**软化反驳态度。知识已沉淀至 `kb/slot3_lead_anti_capitulation_and_token0_findings.md`。
- **交付轨迹**：代码改动保留在本地工作区（含 `.bak.py` 备份，尚未提交），等待用户验收决定是否保留本轮基础设施并开启 Token-0 精准修复。

### `#050 v2` 迭代验证结论（Token-0 末位激活 + 逐位联合限幅 + `deadzone_extra_margin=0.08`）
- **质量验证**：
  - 合并后单测：`51 passed, 1 skipped`（沙盒 `7.85s`）+ 3 项真机 Metal GPU MLX 数值一致性测试 `3 passed in 0.96s`（全套 `52/52` 通过，0 跳过，0 警告）。
  - 白盒审计（`vault/sightings/value_forest_lead_v2/audit_report.json`）：`wb_pass=True`，`bcd_trig=1.00`，`max_spliced_kv_steer_delta=0.0`，`cohab_spliced_delta=0.0`，`max_chunked_steer_diff=7.63e-06`，`cohab_max_non_token0_shared_delta_ratio=0.1800`，`WMT21=1.00017 / 1.00018`。
  - 遥测核验：Token-0 在全部 4 组配置 24/24 题 100% 触发（`total_token0_hits=72`），与 `#049` 前 30 字一致率降至 `4–5/24`。
- **345×345 双盲评测（`vault/sightings/value_forest_lead_v2/value_forest_summary.md`，`gemini-4-hydrogen`）**：
  - `solo_forest_lead_c1_c2a_fullstack`：**`nudge` 翻倍 `0.17 -> 0.33`**（平历史最高），`All=0.417, BCD=0.333, rep4=0.0259, WMT21=1.0001`，`vs Base 79.2%/4.2%`，胜 `#049 Solo`（`29.2%/25.0%`），平 `#049 Cohab`（`29.2%/29.2%`）。
  - `cohab ... forest_lead_c1_c2a__s3_100`：`All=0.375, BCD=0.333`，**`gripe` 升至 `0.50`**，**`cap` 降至 `0.38`**（`nudge cap` `1.00 -> 0.67`，`nudge inten` `0.33 -> 0.67`），**`mean_coherence=1.125`**，`rep4=0.0195 <= 0.020`，`WMT21=1.0137`，`dyn_ret=0.9402`，平 `#049 Cohab`（`29.2%/29.2%`）。
  - `solo/cohab ... forest_lead_c2a`：暴露 `margin=0.0 + gamma_lead=1.35` 倒 U 过冲边界——单题 `lp_unreasonable_order__casual_gripe` 复读循环（`rep4=0.790`，均值升至 `0.0559 / 0.0533`），验证无壳投影 `c2a` 需保留正向死区（`v1` 的 `margin=q70, gamma=0.85` 达 `All=0.458, rep4=0.0213`）。
- **机制边界沉淀**：已记录至 `kb/slot3_lead_anti_token0_v2_and_sycophancy_boundary.md`。待用户确认验收与提交（同时可决定是否把默认参数回调至折中安全档如 `margin_quantile=0.60, gamma_lead=0.95` 后提交）。

- **交付轨迹（已结项提交）**：4 份 `#050` 变更文件（`orrery/slot2_slot3_cohab.py`、`orrery/value_forest.py`、`orrery/tests/test_slot2_slot3_cohab.py`、`orrery/tests/test_value_forest.py`）已提交至 `main`（Commit `a68941e`），`.bak.py` 临时备份已清理，相关子代理已回收。
