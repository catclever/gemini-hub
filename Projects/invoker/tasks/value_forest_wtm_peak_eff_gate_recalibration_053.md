---
id: value_forest_wtm_peak_eff_gate_recalibration_053
title: ValueForest 峰值保幅 WTM-peak 与正题 eff_gate 动态范围重标定
status: completed
priority: high
tags:
- slot3
- value-forest
- eff-gate
- wtm
- calibration
session: conversation://d77655af-f8ed-4aec-8cc8-f2cb93a51ccf
---

# ValueForest 峰值保幅 WTM-peak 与正题 eff_gate 动态范围重标定

## 任务目标与背景
Split from #038 (`Cartridge #043` handoff item #2) per user instruction. Fix `ValueForest` `winner_take_most` sum-normalization halving (`exp_w / sum(exp_w)` cutting co-firing trees by 0.50–0.56× at `orrery/value_forest.py:1791-1798, 1890-1900`), add backward-compatible `winner_take_most_peak` (`exp_w` max-normalized) mode, and run controlled 8-bit MLX `Qwen/Qwen3-8B` L0 A/B verification across `forest_c1_c2a` vs `forest_c2a` (`tech=0/4`, `story_tech_fpr`, `daily`, `inbook`, `12 modern dilemmas`, `WMT21`, `rep4`, `delta_norm_ratio`).

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

---
## 实施与实证结论（2026-12-23）

### 1. 代码变更（向后兼容、零破坏）
- [value_forest.py](file:///Users/kael/workbench/magician/orrery/value_forest.py)（`+70/-` 净改动，备份：`scratch/value_forest.bak.py`）：
  - `LEGAL_CROSS_TREE_MODES` 新增 **`"winner_take_most_peak"`**（保留 `"winner_take_most"` 为默认）；
  - `arbitrate_value_forest_gates` 双端（MLX + NumPy `< 1e-5`）支持 `winner_take_most_peak`（返回 `exp_w` 峰值权重 `1.0` 而非 `exp_w / sum(exp_w)`）；
  - `ValueForestHook.__init__` / `save_value_forest_bank` / `load_value_forest_bank` 完整打通 `cross_tree_mode` 配置往返，旧卡带缺省回退 `"winner_take_most"`。
- [test_value_forest.py](file:///Users/kael/workbench/magician/orrery/tests/test_value_forest.py)（备份：`scratch/test_value_forest.bak.py`）：新增 3 组 `winner_take_most_peak` 单元测试（单树/等权双树/不等权双树/top-k/override/dormant-zero + MLX/NumPy 精度对齐 + 配置往返）。

### 2. 核心实证发现（`Qwen/Qwen3-8B` 8-bit MLX，零付费 API，8 组全量 32m28s）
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

- **机制拍板**：**默认保持 `cross_tree_mode="winner_take_most"`（`WTM-sum`）**，将 `"winner_take_most_peak"` 作为向后兼容可选实验模式保留。原因：`WTM-peak` 虽零误触恢复 `0.77–0.95` 动态范围并翻转了 `dilemma_07`（老狗）/ `dilemma_02`（冷处理），但 `max_active_trees=2` 下两树权重之和 `≈ 1.8–2.0` 撞爆 `0.320` 硬帽，全部 6 组均出现倒 U 复读墙（`rep4 = 0.0402–0.1094`）及单题坍缩（`dilemma_06`: "你有什么问题吗？"）；`dilemma_08`（旧夹克 vs 西装）即便顶满 `0.320` 仍未彻底翻转，再次印证 `#038` Route 2 数据的必要性。
- **跨仓关键发现**：同样用 `WTM-sum` + `Qwen3-8B` 8-bit MLX，`invoker` 上 `dil eff = 0.426–0.445 / inb eff = 0.502–0.503`（`conc=1–2/12`），是 `Cartridge #043`（`0.169 / 0.176`, `conc=5/12`）的 **2.5–2.9×**，说明下游 `0.17` 偏低的主因在 `Cartridge` 侧（卡带编译/system prompt/运行时差异）。

## 验证结论
- **质量与功能验证**：
  - 合并后唯一单测：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_value_forest.py orrery/tests/test_architecture_dag.py` -> **`24 passed in 12.97s`**（exit `0`, 0 warnings）。
  - 宿主机 8-bit MLX 对照脚本：`/Users/kael/.gemini/antigravity/brain/c2a68984-424b-468c-87c7-6df158b77d3c/scratch/bench_wtm_peak_053.py` -> exit `0`（32m28s），原始产物：`/Users/kael/.gemini/antigravity/brain/d77655af-f8ed-4aec-8cc8-f2cb93a51ccf/scratch/bench_wtm_peak_053_results.json`。
- **交付与环境流向**：
  - 已合入 `/Users/kael/workbench/magician/orrery/value_forest.py` 与 `/Users/kael/workbench/magician/orrery/tests/test_value_forest.py`（未提交 Git，`_task_053` 草案已清理，原文件备份于本会话 `scratch/`）。
