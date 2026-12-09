---
title: Phase 4 v3 方案 C+（双轨短意群 + 因果 32-D AR-Flow）50k 对照实验实证结论 (#092)
description: '#092 50k 2-arm verification (3.01 CU on L4): C+ dual-track <=24-char
  micro-chunking consistently beats single full-sentence conditioning (+5.0 pp Ora
  CharAcc, +44% Long, +3.9 pp BigramF1), while pure teacher-forced Causal 32-D AR-Flow
  suffers catastrophic exposure bias and z_god posterior collapse (train ce=0.0110
  yet Train[:200] rollout 28.6%, RT z_god 0.58-0.62 vs #091 bidirectional Flow 0.811).'
date: '2026-12-07'
---

# Phase 4 v3 方案 C+（双轨短意群 + 因果 32-D AR-Flow）50k 对照实验实证结论 (#092)

- **日期**: 2026-12-07
- **代码 Commit**: `0bc3ae7`（`model/phase4_causal_broca_v3_cuda.py`, `evals/verify_phase4_v3_cplus_50k.py`, `tests/test_phase4_causal_broca_v3.py`, `tests/test_verify_phase4_v3_cplus_50k.py`，离线单测 7/7 PASS）
- **硬件与算力**: Colab L4 (`holly_p4_cplus`, `2.73 CU/hr`)，全程仅耗 `3.01 CU`，自动 `DONE_VERIFIED_STOPPED`。

## 1. 两臂 50k 实测数据（1,000 Unseen Val，同口径对比 `#091` 真实数据）

| 实验 / 臂 | Val CharAcc (Pred/Ora) | Short ≤32 | Long 33–88 | BigramF1 | UnigramF1 | OrderRet | RT `z_god` (raw/wht) | Train[:200] CharAcc | Cavity `a=0.85` BigramF1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `#091` 双向 Flow `flat_zgod`（真实基线） | **32.3% / 37.3%** | **41.3%** | **11.9%** | **0.401** | **0.659** | 0.609 | **0.811 / 0.733** | 39.3% | **0.262** |
| `#092` Arm 1 因果 AR-Flow `causal_full_flat` | 22.9% / 25.0% | 30.1% | 6.4% | 0.257 | 0.427 | 0.602 | 0.581 / 0.380 | 29.5% | 0.165 |
| `#092` Arm 2 因果 AR-Flow `cplus_dual_track` | 25.3% / 30.0% | 32.3% | 9.2% | 0.296 | 0.477 | **0.620** | 0.619 / 0.433 | 28.6% | 0.203 |
| `#092` Arm 2b `cplus_chunk_only` (`macro_drop`) | 24.2% / - | 31.1% | 8.4% | 0.284 | 0.466 | 0.610 | 0.609 / 0.419 | - | - |

*(注：`phase4_v3_cplus_report.md` 表格内 `#075/#091` 参考行系脚本硬编码占位值，对比一律以上表 `#091` 原始实测报告为准。)*

## 2. 两大核心发现

1. **正结论 — C+ 双轨短意群切分（`<=24` 字 + `z_god_macro`）本身严格有效**：
   在完全相同的因果左脑上，`cplus_dual_track` 全面压制 `causal_full_flat`（Ora CharAcc `+5.0 pp`、Long `+44%` 相对提升、BigramF1 `+3.9 pp`、UnigramF1 `+5.0 pp`、RT `z_god` `+0.038`、Cavity `a=0.85` `+23%`），且 `macro` 罗盘比 `cplus_chunk_only` 仍有额外 `+1.1 pp CharAcc / +1.2 pp BigramF1` 增益。
2. **负结论 — 纯 Teacher-Forced 因果 AR-Flow 发生严重后验坍缩（丢弃 `z_god`）与曝光偏差脱轨**：
   - 训练态 `ce` 压到 `0.0110`（99.5%+ 教师强制拟合），但同一批 `Train[:200]` 自由滚动却跌至 `28.6%`（比 `#091` 双向 Flow 的 `39.3%` 还低 10.7 pp），`RT z_god` 暴跌至 `0.581–0.619`（`#091` 为 `0.811`）。
   - 原因：因果自回归靠前缀记忆即可把 `ce` 压到 `0.01`，模型停止读取 `z_god`；推理时只要第 0 字或任意 1 字偏 1 格，后续整句立刻脱轨成幻觉。
3. **最优收敛方向**：将 `#092` 验证有效的 **C+ 双轨短意群（`<=20–24` 字每拍 + `z_god_macro`）** 与 `#091` 验证不脱轨、强绑定 `z_god`（`RT z_god=0.811`、`Short=41.3%`）的 **双向并行 32-D Flow** 结合，绝不在 50k–1.6M 左脑里使用纯 Teacher-Forced 因果 AR-Flow。
