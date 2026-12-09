---
title: Phase 2 v3 声带封板 & Phase 4 Gate 3 全息三臂消融实证结论 (#091)
description: Phase 2 v3 pure 32-D translator sealed (99.999% Omni, 99.89% cross-domain,
  MLX parity 9.5e-6) and Gate 3 50k 3-arm ablation results proving 32-D Flow Left
  Brain works (oracle_h_tokens 84.4% BigramF1 / 0.911 OrderRet) while single-vector
  z_god + frozen holo_unfold (-0.61 pp vs flat_zgod) is information-bottlenecked.
date: '2026-12-07'
---

# Phase 2 v3 声带封板 & Phase 4 Gate 3 全息三臂消融实证结论 (#091)

- **日期**: 2026-12-07
- **上游冻结基座**: Phase 1 v3 `charencoder_pt_v3_best` (`step=50,745`, 9/9 PASS) + Phase 0 v4 `p0_v4_muvera_sonar_step_48000`
- **硬件与算力消耗**: Colab A100-SXM4-40GB (`holly_p2_p4_v3`)，共消耗 `12.72 CU`（含首轮 rclone 403 止损 `0.36 CU`），跑完自动 `DONE_VERIFIED_STOPPED`。

## 1. Phase 2 v3 纯 32 维声带翻译器（已封板 · 生产就绪）

- **权重路径**:
  - Drive: `gdrive_catclever:hollyshit/checkpoints/p2_v3/translator_32d_best/` (`translator_32d.safetensors`, `8.3 MB`, `best_step=4000`)
  - Mac 本地: `/Users/kael/workbench/HollyShit/checkpoints/p2_v3/translator_32d_best/`
- **Omni 验证集（2,000 doc-disjoint，211,644 有效 token + 44,356 PAD）**:
  - `sigma=0.00 / 0.05 / 0.10`: `TokAcc = 99.999%`（短句 `100.00%`、长句 `99.999%`，仅错 2 字），`Valid/PAD = 100.00%`
  - `sigma=0.20`: `TokAcc = 99.9986%`（仅错 3 字），`Valid/PAD = 100.00%`
- **跨领域零样本验证（`corpus_planb_50k.jsonl` Val 1,000 条）**:
  - `sigma=0.00..0.10`: `TokAcc = 99.89%`, `Valid/PAD = 100.00%`
  - `sigma=0.20`: `TokAcc = 99.88%`, `Valid/PAD = 100.00%`
- **Apple Silicon MLX 实权数值等价验证**:
  - 真实 `charencoder_pt_v3_best` `h_sub` + 真实 `translator_32d.safetensors`：`vocab_max_diff = 9.537e-6`, `valid_max_diff = 4.292e-6`, `id_match = 100.00%`, `mask_match = 100.00%`, `5/5` 跨语种/公式/标点原样零错字解码。

## 2. Gate 3 Phase 4 v3 左脑 50k 三臂消融（`wave_2plus1`, 1,000 Unseen Val）

| 条件臂 | Val CharAcc (Pred / Ora) | Short<=32 | Long 33–88 | BigramF1 | UnigramBagF1 | OrderRet | RT `z_god` cos | RT PosMAE | RoleSwap | Cavity `a=0.85` BigramF1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `#075 Ref (P1 v2 flat)` | 26.78% / 33.31% | 34.75% | 8.72% | 35.89% | N/A | N/A | N/A | N/A | N/A | 28.60% |
| `holo_unfold` (25 slots from `z_god`) | 31.69% / 37.01% | 40.67% | 11.33% | 39.36% | 65.09% | 0.605 | 0.806 | 0.0632 | 0.0% | 24.38% |
| `flat_zgod` (1024-D `z_god`) | 32.30% / 37.34% | 41.29% | 11.89% | 40.13% | 65.85% | 0.609 | 0.811 | 0.0621 | 0.0% | 26.18% |
| `oracle_h_tokens` (`P_perp(h)` 992-D seq) | **57.44% / 74.61%** | **67.71% (Ora 86.3%)** | **34.16% (Ora 48.1%)** | **84.40%** | **92.62%** | **0.911** | **0.962** | **0.0225** | **20.0%** | **77.76%** |

## 3. 核心科学定论

1. **P1 v3 自身质量相比 P1 v2 (`#075`) 确实显著提升**：同为扁平单向量条件，`flat_zgod` 相比 `#075` 提升 `+5.52 pp` Pred CharAcc、`+6.54 pp` Short、`+3.17 pp` Long、`+4.24 pp` BigramF1。
2. **32 维声带 + 6 层 Flow Matching 左脑架构本身绝非瓶颈**：`oracle_h_tokens`（严格投影剔除 32 维字符子空间、零泄漏 `< 1e-5`）在完全相同的 50k 数据、10k 步、同一套左脑与声带下，直接飙升至 `74.61%` Ora CharAcc、`84.40%` BigramF1、`92.62%` UnigramF1、`OrderRet=0.911`、长句 BigramF1 `73.18%`（`flat_zgod` 仅 `26.02%`），且在 `alpha=0.85` 空腔扰动下仍保持 `77.76%` BigramF1，在 OOD Role-Swap 句上也可生成可读中文并保序（`company_engineer` A/B 双通）。
3. **单 1024-D `z_god` 语义瓶颈 + 确定性冻结 `holo_unfold` 无法支撑高保真长句逐字/有序生成**：
   - `holo_unfold` 相比 `flat_zgod` 不升反降（`-0.61 pp CharAcc / -0.77 pp BigramF1 / -1.80 pp Cavity a=0.85`），印证数据处理不等式（Data Processing Inequality）：对单一 `z_god` 施加冻结展开器无法凭空创造新熵，反而引入展开器误差并稀释 Cross-Attention。
   - 50k 左脑在单一 1024-D `z_god` 下，短句虽能命中词袋（`UnigramF1 69%`），但 33–88 字长句完全退化为乱序词袋汤（`OrderRet 0.44–0.45`，`Long CharAcc 11–12%`），OOD Role-Swap `0%`。
4. **Gate 3 决议**：**Phase 2 v3 声带 = GO（正式封板）；Naive `z_god -> frozen P0 v4 Unfolder -> Left Brain` 直接扩 1.6M = NO-GO（拦截数百 CU 浪费）**。进入下一阶段前必须先解决“单向量 1024-D 瓶颈 vs 多槽位/多向量语义接口带宽”或“目标定义从逐字复现切换为强语言先验语义转述”的架构路线选型。
