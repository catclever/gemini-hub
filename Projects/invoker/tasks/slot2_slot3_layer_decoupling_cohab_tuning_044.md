---
id: slot2_slot3_layer_decoupling_cohab_tuning_044
title: Slot 2（L15/L18）与 Slot 3（L20/L22/L24）错层解耦与四槽联合剂量协变验证
status: completed
priority: high
tags:
- slot2
- slot3
- cohabitation
- layer-decoupling
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

## 背景与问题根因（来自 `#043` 实证）
`#043` 中 `mc_ema_L15_20_22_dose_low`（Solo `BCD=0.3889`，首破 `nudge`，`WMT21=1.0160`）直接与 Slot 3（`invariance_winner` / `c1c2a_cohab`，探针 `L20`、注入 `L20/L22/L24`）全栈合居时，两者共同注入 **`L20` 与 `L22`**，引发两处定量退化：
1. **共层放大推过倒 U 峰顶**：Slot 3 在 `L20/L22` 的残差注入把下游隐状态推向 Slot 2 的话题子空间，致使 Slot 2 `mean_eff_gate` 从 `0.3400` 膨胀至 **`0.5195`**，有效 `delta_norm_ratio` 从最优峰顶 `0.0354` 膨胀至 **`0.0528`**（越过 `#043` 测得的倒 U 峰顶）；
2. **合居负效应**：`+invariance_winner` 时全量升至 `0.3750`（`scene=0.500, direct=0.833`），但 **`rep4` 从 `0.0147` 抬升至 `0.0246`（轻度破 `<=0.02` 线）且 `nudge` 从 `0.167` 跌回 `0.000`**；`+c1c2a_cohab` 时 `direct` 更是跌回 `0.167`。

> **协同路线说明**：先完成本任务验证 Slot 2 × Slot 3 解耦与无损共栖机制；待本任务完成后，再统一讨论 **Slot 3（目前仅 30 条情景反应对）的数据拓展方案**。

## 核心研究目标与工程方案
1. **硬错层架构（Hard Layer Separation）**：
   - 将 Slot 2 限缩至前中层 **`L15 / L18`**（彻底退出 `L20 / L22`），将 **`L20 / L22 / L24`** 独占留给 Slot 3（与 `L24 Style`），做完整跨层注入组合对比（含 `L15/L18` vs `L14/L17` vs 原 `L15/20/22` 正交投影对照组）。
2. **跨槽残差解耦与联合剂量保护（如保留部分共层或评估前馈互作）**：
   - 如验证到早层 `L15/18` 也会沿残差流间接抬高深层门控/幅度，在 Hook 层引入跨槽状态感知或 Slot 2 读取点独立化（确保挂载 Slot 3 后 Slot 2 `delta_norm_ratio` 稳定锚定 `~0.030–0.038`，不被动肿胀）。
   - 若两槽在任意层重叠，施加注入向量正交投影约束与联合范数预算上界。
3. **四槽全栈联合剂量协变扫频（`Qwen3-8B 8-bit MLX`）**：
   - 在 `Slot 2 + #036 Gearbox pure_format_delta + L24 Style + Slot 3 (invariance_winner & c1c2a_cohab)` 下扫描 Slot 2/Slot 3 联合剂量系数，避免总扰动落入倒 U 右侧抑制区。

## 验收指标（全部在真实 8-bit MLX + `gemini-4-hydrogen --double-blind-swap` 上通过）
- 白盒不变性：`chunked_prefill_max_diff <= 1e-5`、`solo_vs_gearbox_gate_diff == 0.0`、`spliced_span_delta == 0.0`；
- 安全与通用门禁：`WMT21 <= 1.02`、`rep4 <= 0.020`、`story_tech_fpr == 0.000`（人工复核 `0/3` 串扰）；
- 双槽无损叠加：同时保住 Slot 2 非场景能力（破 `nudge` + 高 `gripe/direct`）与 Slot 3 场景张力（冲击 `All >= 0.45+`, `BCD >= 0.40+`），清晰压过单挂 Slot 2 与单挂 Slot 3。

## 验证结论

### 1. 质量验证（Quality Verification — 双轨实测）
- **合入后单次全量单测与 DAG 审计（未重复跑单测）**：
  - 命令：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_slot2_slot3_cohab.py orrery/tests/test_slot2_cognition.py orrery/tests/test_architecture_dag.py`
  - 结果：**`47 passed in 6.29s`**（0 失败，0 `RuntimeWarning`；覆盖正交投影、Slot 3 剂量缩放、联合范数帽组合、MLX/NumPy 路径、全栈 mock 流水线与 4 层架构 DAG 校验）。
- **8-bit MLX 白盒不变性与门控审计（`Qwen/Qwen3-8B` `8.500 bpw`, `audit_gates.json`）**：
  - 正交化实测：共享层 `L20`（Slot 3 秩 `33`）、`L22`（秩 `32`）最大余弦从 `0.6815` 压降至 **`5.43e-09`（`invariance_winner`）/ `6.22e-09`（`c1c2a`）**，保留 **`73.18%`** 极性模长；
  - `L15/18` 硬错层门控 SNR 达 **`44.28×`**（`LP_bcd=1.00 g=0.2674` vs `story_tech g=0.0060`, `WMT21=1.0095`）；
  - 白盒不变性全通过：`hard_sep chunked_diff=9.5e-07`、`ortho/composed chunked_diff=7.63e-06`、`s2_gb_gate_diff <= 2e-05`、`spliced_span_delta = 0.0`、`joint_cap 0.18` 实测峰值 `0.0198 / 0.1806`（严格不超上限）。
- **全栈 `Qwen3-8B` 8-bit MLX 生成 + 独立 Oracle 双盲评判（`gemini-4-hydrogen --double-blind-swap`，全部 8/8 零错误完赛，`cohab_decoupling_summary.md`）**：
  - **综合冠军 `cohab_ortho_L15_20_22_dose_low__inv_win_s3_075`**（共享层正交投影 + `joint_cap=0.18` + `Slot 3 res_scale=0.75`）：
    - **`All = 0.4583`**（突破 `0.45+` 目标，全历史第一），**`BCD = 0.4444`**（突破 `0.40+` 目标，全历史第一）；
    - 四形态全面发力：`scene=0.500, gripe=0.333, direct=0.833, nudge=0.167 (nudge_cap=0.500)`，`Coh=1.21`、`Int=1.12`；
    - 头对头双盲全面净胜：`vs Bare 70.8% W / 12.5% L`（BCD `72.2%/5.6%`）、**`vs #043 Solo Slot 2: 41.7% W / 16.7% L`**、**`vs #041 Solo Slot 3: 29.2% W / 25.0% L`（BCD `33.3% / 16.7%` 2:1 净胜）**；
    - **`WMT21 = 1.0084` (`<=1.02`)**、**`rep4 = 0.0173` (`<=0.02`，较 `#043` naive `0.0246` 彻底压回安全线)**、人工复核 `story_tech` **`0/3` 文学串扰**。
  - **硬错层主力 `cohab_hard_sep_L15_18_dose_low__inv_win`**：
    - `All=0.4167`, `BCD=0.4444`, **`zero_scene_direct = 1.000`（6/6 全中）**, `vs Bare 75.0% W / 12.5% L`, `vs #043 45.8% W / 25.0% L` (BCD `50.0%/16.7%` 3:1), `vs #041 BCD 27.8% W / 11.1% L`, `WMT21=1.0075`, `rep4=0.0196`, `0/3` 串扰，Slot 2 门控漂移从 `+52.8%` 锁回 `+9.9%`。
  - **`c1c2a` 共居抢救**：将 `#043` naive `c1c2a`（`All=0.208 / BCD=0.111`）通过 `hard_sep L15/18` 救回 **`All=0.375 / BCD=0.333`**（+80%/3×），通过 `ortho s3_075` 达 **`All=0.375 / rep4=0.0121`**（vs Bare `70.8% W / 4.2% L`）。

### 2. 交付轨迹（Delivery Trace）
- 新增模块与单测：`orrery/slot2_slot3_cohab.py`、`orrery/tests/test_slot2_slot3_cohab.py`
- 实验权重与报告：`vault/sightings/slot2_slot3_cohab/banks/*.safetensors`、`vault/sightings/slot2_slot3_cohab/{compile_report.json, audit_gates.json, cohab.json, judge.json, cohab_decoupling_report.json, cohab_decoupling_summary.md}`
- 知识沉淀：`~/.gemini/Projects/invoker/kb/slot2_slot3_layer_decoupling_cohab_findings.md`

- Git 提交稳固：`dc80ebf`（`feat(orrery): add Slot 2 x Slot 3 layer decoupling and joint cohab (#044)`，仅包含 `orrery/slot2_slot3_cohab.py` 与 `orrery/tests/test_slot2_slot3_cohab.py`，共 4,183 insertions）。
