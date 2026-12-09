---
title: Phase 4 v3.5 双轨短意群 + 双向并行 32-D Flow 50k 验毒结论 (#093 — NO-GO)
description: '#093 50k 2-arm verification (3.17 CU on L4): Dual-Track Bidir 32-D Flow
  sets new single-z_god record (Overall 33.8% / Ora 41.7%, Long 17.7% +49% vs #091,
  Cavity85 0.314 with 30% spherical aug) but fails all 3 Go/No-Go gates and outputs
  character soup on unseen non-template 12-16 char clauses, pinpointing two entangled
  root walls (K=1 z_god bandwidth vs 50k from-scratch char-flow language prior).'
date: '2026-12-08'
---

# Phase 4 v3.5 双轨短意群 + 双向并行 32-D Flow 50k 验毒结论 (#093 — NO-GO)

- **日期**: 2026-12-08
- **代码 Commit**: `6d41132`（`model/phase4_dual_track_bidir_v35_cuda.py`, `evals/verify_phase4_v35_bidir_50k.py`, 离线单测 7/7 PASS in `1.40s`）
- **硬件与算力**: Colab L4 (`holly_p4_v35`, `2.73 CU/hr`)，两臂全跑完仅耗 `3.17 CU`，自动 `DONE_VERIFIED_STOPPED`（余额 `1242.64 CU`）。

## 1. 两臂 50k 实测数据（1,000 Unseen Val，严格同口径对比 `#075/#091/#092`）

| Model / Arm | CharAcc Pred | CharAcc Ora | Short ≤32 | Long 33–88 | Long BigramF1 | BigramF1 | UnigramF1 | OrderRet | RT `z_god` | Cavity85 | NonStut |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `#075` Ref (P1 v2 flat) | 26.8% | 33.3% | 34.8% | 8.7% | - | 0.359 | - | - | - | 0.286 | - |
| `#091` `flat_zgod` (Bidir full) | 32.3% | 37.3% | **41.3%** | 11.9% | 0.260 | 0.401 | **0.659** | 0.609 | **0.811** | 0.262 | - |
| `#092` `cplus_dual_track` (Causal AR) | 25.3% | 30.0% | 32.3% | 9.2% | - | 0.296 | 0.477 | 0.620 | 0.619 | 0.203 | - |
| **`#093` `cplus_bidir_clean`** | **33.8%** | **41.7%** | 40.7% | **17.7%** | **0.302** | 0.401 | 0.636 | **0.631** | 0.748 | 0.261 | **98.8%** |
| `#093` `cplus_bidir_clean` (`chunk_only`) | 32.8% | - | 39.7% | 17.0% | 0.299 | 0.393 | 0.626 | 0.628 | 0.741 | - | 98.9% |
| **`#093` `cplus_bidir_cavity`** (`30%` 球面扰动) | 31.7% | 41.6% | 38.7% | 15.7% | 0.295 | 0.396 | 0.632 | 0.627 | 0.751 | **0.314** | 98.7% |
| `#091` `oracle_h_tokens` (Upper Bound) | **57.4%** | **74.6%** | **67.7%** | **34.2%** | **0.732** | **0.844** | **0.926** | **0.911** | **0.962** | **0.778** | - |

## 2. 三道硬门槛裁决：**NO-GO（拦截 1.6M 盲目扩训）**

- Gate 1（长句破壁）：`Long CharAcc >= 25%`（实测 `17.7%`，相对 `#091` `11.9%` 虽涨 `+49%` 但未达线）& `Long BigramF1 >= 38%`（实测 `30.2%`）-> **FAIL**
- Gate 2（整体越线）：`Overall CharAcc >= 38%`（实测 `33.8%` / Ora `41.7%`）& `BigramF1 >= 46%`（实测 `40.1%`）-> **FAIL**
- Gate 3（零坍缩）：`RT z_god >= 0.82`（实测 `0.748`）& `NonStut >= 97%`（实测 `98.8%`）-> **FAIL**
- 亮点：`cplus_bidir_clean` 创下单向量 `z_god` 左脑最高纪录（`Ora 41.7% / Long 17.7% / Train[:200] 46.8%`），`cplus_bidir_cavity` 将空腔 `a=0.85 BigramF1` 从 `0.261` 抬到 `0.314`（`a=0.55` 翻倍 `0.055 -> 0.111`）。

## 3. 关键诊断发现（揭开最底层的双墙缠绕）

即便在 **仅 12–16 字的单拍短句**（`BIOS set up.`、`Nueva Vizcaya.`、`小猫一直在院子里追逐那只灰老鼠`）上，所有基于 `1 × 1024-D z_god`（有效维 `PR=60.7`）+ 50k 从零训练的 32-D 左脑均只能精准还原高频模板句（`1. 建立清晰的沟通渠道：`、`1. Define your goals:`），对未见非模板句全部输出不可读字符汤（Role-Swap `BigramF1=0.007`）。

这表明目前存在两堵尚未解耦的底层墙，必须在任何 1.6M 重投入前做一次低成本双墙解耦诊断：
1. **墙 A（接口带宽墙）**：单向量 `z_god` (`K=1`, `PR=60.7`) 信息容量不足，需测 `K=1 vs 4 vs 8` 有序纯语义槽位（`P_perp(h)` 分块/池化）在同套 50k 32-D 双向 Flow 上是否立即像 `oracle_h_tokens` 一样跳出通顺句。
2. **墙 B（语言先验墙）**：50k 从零训的纯字符流解码器缺乏中文语法/拼写先验；需用预训练小语言模型（如 `Qwen2.5-0.5B`）直接以冻结 `P1 v3 z_god` 为软前缀做解码探针（SONAR/Vec2Text 范式），直接测量“单向量 `z_god` 本身究竟含不含足够的可读语义”。
