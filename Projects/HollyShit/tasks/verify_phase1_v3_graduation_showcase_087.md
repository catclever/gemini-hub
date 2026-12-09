---
id: verify_phase1_v3_graduation_showcase_087
title: Phase 1 v3 离线毕业验收与本地 2k 池全息流形体检套件（门禁 1 & 门禁 2）
status: completed
priority: high
tags:
- phase1-v3
- eval
- graduation-gate
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 1 v3 离线毕业验收与本地 2k 池全息流形体检套件（门禁 1 & 门禁 2）

## 任务目标与背景
构建 Phase 1 v3 (`HolographicCharEncoderV3CUDA`) 永久离线毕业验收与本地 2,048 句未见池体检套件（对标 `#085` `verify_phase0_v4_showcase.py`），涵盖门禁 1（32-D 声带子空间 Top-1 / PR / PC1 / 同字异义解耦 / `<PAD>` 零泄漏）与门禁 2（1024-D 全息 `z_god` 池几何、跨 6 师/SONAR 关系秩相关 Spearman、零跳连 `HierarchicalGodUnfolderV4CUDA` 角色互换 `max|Δpos|` 对比 P0 v4 老师天花板、PAWS `#076` 校准、SLERP 连续漫步与冻结 `NextClauseHead` 因果方向）及离线单测。

### 目标文件
- `evals/verify_phase1_v3_showcase.py`
- `tests/test_verify_phase1_v3_showcase.py`

### 参考知识库
- `kb/phase0_v4_step48000_graduation_verification_085.md`
- `kb/phase0_v4_muvera_sonar_hierarchical_god.md`
- `kb/surpass_teacher_noncommutative_pooling_verification_076.md`
- `kb/pytorch_amp_fp16_and_mps_layernorm_gotchas.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（Track 1）**：
  - 离线单测：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_verify_phase1_v3_showcase.py` -> **8/8 tests PASSED in 2.499s**（exit code 0，全离线覆盖 6 节流程、CPU-FP32 `eigvalsh`、`#049` 零跳连、mock SONAR + 6 师 `.npz` + `--compare_ckpt` + JSON 导出与权重只读校验）。
  - 实机本地 2,048 句池门禁 1 & 门禁 2 体检（Apple MPS FP32，`step_32000` vs `step_16000`，对照冻结 `p0_v4_muvera_sonar_step_48000` 老师 + 5 师 `.npz` + 离线 SONAR）：
    - **Gate 1（32-D 声带轨）**：**4/4 FULL PASS** — `char_top1 = 100.00%`（60,038 tokens）、`PR = 31.83`、`PC1 = 3.62%`、`Stiefel = 0.0166`、`<PAD> diff = 0.0`、5/5 句逐字还原 `100%`、同字异义解耦 Gap `+0.5100`。
    - **Gate 2（1024-D 全息流形）**：**4/5 PASS（Epoch 2 末进度 63.5%）** — `RelSpearman (6T+P0v4) = 0.9092`（PASS ≥0.90，较 `16k` `0.8955` 上升）、`Paraphrase Top-1 = 100.0%`（Gap `+0.4639`）、`z_god PR = 55.57`（PASS ≥40，较 `16k` `50.18` 上升）、`Next Fwd>Rev = 62.24%`（PASS ≥58%，`AdjAUC = 0.9516`，8 组零重叠下句 Top-1 `87.5%`）；唯一差临门一脚项 `long_swap_max_delta_pos = 0.2849`（较 `16k` `0.1920` 暴涨 `+0.0929`，达老师上限 `0.360` 的 `72.5%`，其中前两组已达 `0.411 / 0.366`、PAWS 角色互换已达 `0.383`，仅受老师上限仅 `0.170` 的第 3 组拉低）。
    - **关键实测洞见**：未见 2,048 池上 `Student Unfold vs MUVERA GT` 为 `L1 Gate=72.99% / L2 Gate=71.38% / L2 PosMAE=0.1573`（`16k -> 32k` 仅缓升 `~0.3%`），实证纯字符猜随机 SimHash 边界存在固有翻转噪声，进一步印证 Gate 3（`#089` Phase 4 50k 破局验证）作为下游实证门禁的必要性。
- **交付产物**：[evals/verify_phase1_v3_showcase.py](file:///Users/kael/workbench/HollyShit/evals/verify_phase1_v3_showcase.py)、[tests/test_verify_phase1_v3_showcase.py](file:///Users/kael/workbench/HollyShit/tests/test_verify_phase1_v3_showcase.py)，实测报告落盘 `scratch/gate2_step32k_vs_16k.json`。

- **交付与环境流向（Track 2）**：Commit `9769b03` 已推送至 `catclever/HollyShit` `origin/main`（`f579dbe..9769b03`），`kb/playbook.md` 已同步更新。
