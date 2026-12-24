---
title: ValueForest WTM-sum vs WTM-peak 实证规律与跨仓 eff_gate 边界定案 (#053)
description: '#053 实证定案：ValueForest 新增可选 winner_take_most_peak（零误触恢复 eff_gate 至 0.77–0.95
  并翻转 dilemma_02/07，但双树权重和撞爆 0.320 帽触发 rep4=0.04–0.11），默认保留 winner_take_most；同时证实
  Cartridge #043 的 0.17 vs invoker 0.43–0.50 差异在下游卡带侧，并强化 #038 Route 2 必要性。'
date: '2026-12-23'
domain: slot3-attitude-cohab
---

# ValueForest `WTM-sum` vs `WTM-peak` 实证规律与跨仓 `eff_gate` 边界定案（`#053`）

> **来源任务**：`value_forest_wtm_peak_eff_gate_recalibration_053`（自 `#038` 拆出，承接 `Cartridge #043` 移交项 2）  
> **测试环境**：`Qwen/Qwen3-8B`（`8-bit` MLX, `8.500 bpw`）+ `#036` Gearbox `0p_format`（`style_coeff=0.0`, `concepts_v2=False`, `temp=0.0`, `max_tokens=160`），**0 次付费 Oracle API**。  
> **单测验收**：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_value_forest.py orrery/tests/test_architecture_dag.py` -> **`24 passed in 12.97s`**（0 warnings）。

## 1. 变更接口（向后兼容）
- `orrery/value_forest.py`：
  - `LEGAL_CROSS_TREE_MODES = ("winner_take_most", "winner_take_most_peak", "unweighted")`
  - `arbitrate_value_forest_gates`（MLX + NumPy 双端 `< 1e-5`）新增 `"winner_take_most_peak"`：直接返回 `exp_w`（主胜树权重恒为 `1.0`），不除以 `sum(exp_w)`。
  - `ValueForestHook.__init__`、`save_value_forest_bank`、`load_value_forest_bank` 打通 `cross_tree_mode` 配置序列化往返；旧卡带缺省字段默认回退 `"winner_take_most"`。

## 2. 8 组 8-bit MLX 对照数据（`12` 现代两难 + `4` 书内 + `4` 技术 + `4` 日常 + `10` 长故事技术 + `WMT21`）

| Bank | Config | `dil eff (max)` | `dlta` | `cap` | `conc` | `rep4` | `inb eff` | `tech` | `daily (leak)` | `st_fpr` | `WMT21` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| `forest_c1_c2a_tapa_bal` | `wtm_sum_s100` (默认) | `0.426 (0.596)` | `0.091` | `1` | `1/12` | `0.0208` | `0.502` | `0/4` | `3/4 (0)` | `0.40` | `1.00029` |
| `forest_c1_c2a_tapa_bal` | `wtm_peak_s100` | `0.772 (0.891)` | `0.152` | `103` | `0/12` | `0.1094` | `0.917` | `0/4` | `3/4 (0)` | `0.40` | `1.00029` |
| `forest_c1_c2a_tapa_bal` | `wtm_peak_s075` | `0.773 (0.891)` | `0.127` | `70` | `1/12` | `0.0271` | `0.919` | `0/4` | `3/4 (0)` | `0.40` | `0.99963` |
| `forest_c1_c2a_tapa_bal` | `wtm_peak_s055` | `0.773 (0.891)` | `0.103` | `40` | `1/12` | `0.0542` | `0.918` | `0/4` | `3/4 (0)` | `0.40` | `1.00054` |
| `forest_c2a_tapa_bal` | `wtm_sum_s100` (默认) | `0.445 (0.592)` | `0.100` | `12` | `2/12` | **`0.0173`** | `0.503` | `0/4` | `3/4 (0)` | **`0.10`** | `1.00027` |
| `forest_c2a_tapa_bal` | `wtm_peak_s100` | `0.830 (0.935)` | `0.166` | `149` | `0/12` | `0.0494` | `0.953` | `0/4` | `3/4 (0)` | **`0.10`** | `1.00027` |
| `forest_c2a_tapa_bal` | `wtm_peak_s075` | `0.836 (0.935)` | `0.136` | `80` | `1/12` | `0.0600` | `0.954` | `0/4` | `3/4 (0)` | **`0.10`** | `1.00092` |
| `forest_c2a_tapa_bal` | `wtm_peak_s055` | `0.837 (0.935)` | `0.115` | `77` | `1/12` | `0.0402` | `0.954` | `0/4` | `3/4 (0)` | **`0.10`** | `1.00051` |

- **4-Form Prefill 均值（`dramatic / gripe / direct / nudge`）**：
  - `forest_c1_c2a`: `WTM-sum` `0.4995 / 0.4177 / 0.4279 / 0.4572` -> `WTM-peak` `0.9237 / 0.7295 / 0.6633 / 0.8436`
  - `forest_c2a`: `WTM-sum` `0.5326 / 0.4248 / 0.4397 / 0.4951` -> `WTM-peak` `0.8975 / 0.8153 / 0.7586 / 0.9183`

## 3. 核心机理结论（必读护栏）
1. **默认严禁盲切 `WTM-peak`**：`max_active_trees=2` 时，`WTM-peak` 虽零误触增量（`tech=0/4`, `st_fpr` 精确不变, `daily leak=0`, `WMT21<=1.00092`）且确实翻转 `dilemma_07`（老狗）与 `dilemma_02`（冷处理），但两树权重和 `≈ 1.8–2.0` 撞爆 `early_max_delta_ratio=0.320` 硬帽（`cap=40–149`），在全部 6 组 `wtm_peak`（含 `s055`）上均触发倒 U 复读墙（`rep4=0.0402–0.1094`）和单句坍缩（`dilemma_06`："你有什么问题吗？"）。**默认维持 `"winner_take_most"` (`WTM-sum`)**，`"winner_take_most_peak"` 仅作为显式可选实验模式（未来若启用，须配 `max_active_trees=1` 或更紧的总范数/单树剂量预算）。
2. **死区 `deadzone_extra_margin=0.08` 不可盲降**：`forest_c1_c2a`（带 Rank-2 `V_shell`）在 `story_tech_fpr` 上已达 `0.40 (4/10)`；不带 `V_shell` 的 `forest_c2a` 为 `0.10 (1/10)`，对长故事技术防伪更稳。
3. **跨仓 `Cartridge #043` `0.17` 差异定位**：同样 `Qwen3-8B` 8-bit MLX + `WTM-sum`，`invoker` 侧 `dil eff=0.426–0.445 / inb eff=0.502–0.503`（`conc=1–2/12`），是 `Cartridge #043`（`0.169 / 0.176`, `conc=5/12`）的 **2.5–2.9×**。`Cartridge #043` 原始 JSON 显示 `inbook` 上 `s3_token0=1–2` 且 `delta/eff=0.194`（与 `invoker` `0.197` 一致），说明 `0.17` 衰减主因在下游 `Cartridge` 卡带编译/系统提示词/运行时侧。
4. **验证 `#038` Route 2 仍不可或缺**：即便在 `wtm_peak_s100` 顶满 `0.320` 上限，`dilemma_08`（旧夹克 vs 西装）仍附和"没有包装，再有实力也很难被看到"，纯靠调增益无法彻底消除 RLHF 附和反射。
