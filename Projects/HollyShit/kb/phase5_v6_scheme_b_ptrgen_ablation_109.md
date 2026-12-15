---
title: Phase 5 v6 方案 B (gated_deltanet_ptrgen) 3 种子新门禁实测与根因定位 (#109)
description: '#109 方案 B (gated_deltanet_ptrgen) 在修复后 3 种子新门禁上与 gated_deltanet_pure
  战平 (tie: 76.9% [72.5,80.8] vs 79.6% [75.7,83.6])；定位两大根因：(1) prompt 整句 vs ans <=12t
  微拍粒度错位导致 Gate1 微拍 pi 被压到 0.221 未触发精确拷贝；(2) 1024->256 学习型投影在 40 训练实体上丢失未见实体匹配能力，导致
  G2A 仍 51.4% 落后零参数原空间内积 B1 (72.9%)。'
date: '2026-12-15'
---

## 1. 方案 B (`gated_deltanet_ptrgen`) 三种子新门禁对照（Mac MPS，700 steps / 3 seeds / 严格未见验证集 `240` 条）

> 原始报告：[phase5_v6_reasoning_ablation_report.md](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/r3_ptrgen_ablation_109/phase5_v6_reasoning_ablation_report.md) · [phase5_v6_reasoning_ablation_report.json](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/r3_ptrgen_ablation_109/phase5_v6_reasoning_ablation_report.json)
> 单元测试：`tests/test_phase5_v6_reasoning_deltanet.py` **`12/12 PASS`**（`11.547s`）

| 臂 / 基线 | 参数量 | Primary R@1 (wht, 95% CI) | G1 R@1 (`cos_wht`) | G2A R@1 (`cos_wht`) | G2B R@1 (`cos_wht`) | G5 R@1 (`cos_wht`) | 闭环 G1 Hit | Selector `top1` / `A_cov` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `gated_deltanet_pure` | 17,141,831 | **79.6% [75.7, 83.6]** | 88.2% (0.582) | 49.3% (0.635) | 100.0% (0.724) | 89.6% (0.579) | 6.2% [2.1, 11.5] | 66.6% / 78.8% |
| `gated_deltanet_ptrgen` | 18,146,962 | 76.9% [72.5, 80.8] | 77.8% (0.623) | 51.4% (0.629) | 99.3% (0.702) | 79.9% (0.561) | 7.3% [2.1, 12.5] | **77.5% / 95.3%** |
| *B0 copy-best-fact (wht)* | 0 | 54.2% | 100.0% (0.957) | 62.5% (0.395) | 0.0% (0.643) | 100.0% (0.718) | — | — |
| *B1 iter-hop (wht)* | 0 | 54.9% | 0.0% (0.335) | **72.9%** (0.227) | 91.7% (0.221) | 0.0% (0.217) | — | — |
| *B2 last-fact (wht)* | 0 | 56.9% | 33.3% (0.619) | 45.8% (0.291) | 91.7% (0.221) | 33.3% (0.418) | — | — |

- **统计裁决**：**`tie`**（Primary 95% CI 重叠：`[75.7, 83.6]` vs `[72.5, 80.8]`）。
- **指针门控实测 (`ptr_pi`)**：`loss_ptr = 0.0026`, `loss_ptr_gate = 0.1250`, `G1 = 0.221`, `G2A = 0.012`, `G2B = 0.001`, `G5 = 0.059`, `Direct = 0.001`。

---

## 2. 两个根因级发现（彻底看清为何指针未触发与为何多跳打不过零参数 B1）

1. **指针门控在 Gate 1 微拍上几乎从未开启（`G1 ptr_pi = 0.221 < 0.80`）——粒度错位**：
   - `prompt_beats` 是整句事实（约 17 tokens，如 `曙光云谷负责刷新路由，指标为785。`），而 `ans_beats` 被 `split_into_micro_chunks_by_tokens(..., max_chunk_tokens=12)` 切成了两个半句微拍；
   - 半句微拍与整句 `prompt_beat` 的余弦 `< 0.72`，导致无标签余弦自监督在**所有 Gate 1 微拍上都把 `pi` 压向 `0.0`**（只有 `macro` 拿到 `pi -> 1`），因此推理期 `copy_snap_threshold=0.80` 几乎从未在微拍触发，`#098` 左脑依然只收到 `cos_wht ≈ 0.62` 的模糊流生成向量（闭环 G1 Hit 仍停在 `7.3%`）。
   - 若要让微拍真能触发 `alpha = 1.00` 拷贝，`prompt_beats` 必须与 `ans_beats` 同粒度（或同时索引整句 + `<=12 token` 子拍，让微拍与对应子拍余弦达到 `1.00`）。

2. **为什么所有 17M–19M 参数的右脑在重设 Gate 2A 上都停在 ~50%，打不过 0 参数的 B1（`72.9%`）？——未见实体跨维瓶颈**：
   - 训练集与验证集实体 **0% 重叠**（训练集仅 40 个实体）。
   - B1 之所以能零样本拿到 `72.9%`，是因为它**直接在冻结的 1024-D P1 `z_god` 原空间**计算 `cos(u_cur, prompt_u_j)`（P1 v3 已经把任意未见实体的表征对齐在 1024-D 空间里）；
   - 而 `LatentPromptPointerHeadV6` 与 `GatedDeltaNet` 将 1024-D 未见实体压缩进学出来的 `256-D` 线性投影 `W_q(h) · W_k(u)`，在仅 40 个训练实体上过拟合了训练实体子空间，无法在未见实体之间做精确多跳匹配！
   - **架构启示**：跨未见实体的指针打分必须包含**保距残差（冻结 1024-D 空间内的直接内积 `cos(u_prev, prompt_u_j)` + 可学习低秩/门控偏置）**，而不是全盘替换成 `1024 -> 256` 的自由线性投影。
