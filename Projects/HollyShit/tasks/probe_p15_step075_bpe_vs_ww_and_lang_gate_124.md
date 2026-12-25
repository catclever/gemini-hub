---
id: probe_p15_step075_bpe_vs_ww_and_lang_gate_124
title: Step 0.75 本地探针：子词 vs 原始全频整词切分对比与 z_god 语言门线性可分性实测
status: completed
priority: high
tags:
- phase1.5
- phase4
- probe
- bpe
- routing
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Step 0.75 本地探针：子词 vs 原始全频整词切分对比与 z_god 语言门线性可分性实测

## 任务目标与背景
Step 0.75 (0-CU local MPS) empirical probe deciding two concrete architecture choices for P1.5 + Phase 4 v4.6:
1. Subword (BPE 8k/16k, Unigram 8k/16k) vs Raw-Frequency Whole-Word (8k/16k, zero web2 intersection!) on strictly held-out Val English beats (`val_omni_en` 7,063 beats + `val_50k_en` 271 beats): atomic word rate, letter-fallback rate, slot counts (p50/p90/p95/p99), `<=12` & `<=16` slot rates with 1,000-resample bootstrap 95% CIs.
2. Beat `z_god` Linear Language Gate (`PURE_ZH` / `PURE_EN` / `MIXED` 3-class + binary EN-cartridge routing) evaluated on clean `k=1024`, coarse `k=128`, and calibrated noisy coarse (`cos~0.63`) Val beats with 95% CIs and full confusion matrices.

Decision Criteria:
- Pick Subword if `<=16` slot rate >= Whole-Word and letter-fallback == 0% (eliminating #120 char-fallback path).
- Adopt per-beat language routing if linear language gate reaches >= 99% on PURE_ZH vs PURE_EN (and inspect MIXED behavior + noisy coarse robustness).

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：本地 MPS 零成本实测（`probe_p15_step075_bpe_and_lang_gate.py`，`14.82s`，exit 0，`0 CU`）：
   - **Part 1（7,063 条 `omni` 英文 Val 拍 + 271 条 `50k` 拍，无 `web2` 过滤）**：`BPE_16k`（`12,464` 词片）/ `BPE_8k`（`8,192` 词片）均实现 **`100%` 覆盖、`0.0%` 字母回退**、`atom1 = 90.97% / 87.04%`、槽数 `p50/p95 = 7/13–14`、**`<=16` 槽 `97.17% [96.74, 97.56]` / `97.11% [96.69, 97.52]`**，全面击败原始全频整词 `WW_raw_16k`（`<=16: 90.02%`、字母回退 `6.54%`）与 `Unigram`（`atom1` 仅 `69.9%`）。
   - **Part 2（`z_god` 线性语言门，800 ZH + 800 EN + 121 MIXED）**：`clean_k1024` 与 `coarse_k128` 二分类均达 **`99.81% [99.56, 100.0]`**（`ZH=99.62% / EN=100.0%`），未加噪训练直接测 `cos=0.65` 强噪粗向量仍有 `97.56% [96.75, 98.31]`；3 分类 `clean_k1024 = 98.78%`。
2. **交付与环境流向**：实测结论已写入 `kb/p15_step075_bpe_vs_ww_and_lang_gate_124.md`，原始结果存放在会话 `scratch/probe_p15_out/probe_p15_step075_results.json`（源码仓库保持干净）。
