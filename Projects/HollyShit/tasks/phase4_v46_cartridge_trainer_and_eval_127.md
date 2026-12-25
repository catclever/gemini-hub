---
id: phase4_v46_cartridge_trainer_and_eval_127
title: Phase 4 v4.6 Cartridge Trainer + Eval Suite (Step 1 Card C)
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 4 v4.6 Cartridge Trainer + Eval Suite (Step 1 Card C)

## 任务目标与背景
Depends on Card B. training/train_phase4_v46_cartridge_left_brain_cuda.py (base #098 frozen; trains en cartridge rows/head/format/LoRA, coarse_lora, lang gate with noisy coarse augmentation) + training/phase4_v46_eval_suite.py (ZH k1024 no-regression vs #098 73.2/77.9/0.49, EN EnValid%, OrderRet, word repeat/omission, chrF, LenMAE, lang-gate acc). Local tiny smoke + unit tests.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量验证（单次合并单测）：`.venv/bin/python -m unittest tests.test_phase4_v43_simplex_flow tests.test_phase4_v46_cartridge_left_brain tests.test_phase4_v46_cartridge_trainer -v` → **Ran 35, OK, 0 failures, 0 skipped, 7.524s**（含 `v4.3` 5 项回归、`v4.6` 模型与真实 `#098` CPU 逐比特校验 22 项、`v4.6` 训练与 6-Gate 评测 8 项）；CLI `--help` 与 `py_compile` 均 exit 0。
- 关键审查修补：
  1. 修复 Gate 2 Condition-Swap 上下文泄露、CondSwap 语义、`val_gta_eval_pack.pt` GT 基准对齐、短文本 chrF 精度虚高与 Gate 1 `length_predictor`/`ctx_tokens` 覆盖。
  2. 修复最终导出扩展名为 `.safetensors` 原子落盘、显式缺失 `--resume_ckpt` 报错、Graveyard `#120` 禁止向 `coarse_lora` 混入 `k>=d_z` 强校验、BF16-only CUDA autocast 与 `piece_init_cache.pt` 词表哈希校验。
  3. 同步修复 `boost_alnum_ptr` 在 `V_en` 空间的 ID 错配（`phase4_v43_simplex_flow_cuda.py` 新增向后兼容 `boost_ptr_mask`，`EnCartridgeViewV46` 改为仅对透传数字 `'0'..'9'` 与 `CASE_UPPER`/非首槽 `CASE_TITLE` 加权，不再误伤 BPE 高频子词 `48..57`/`65..90`）。
- 交付：推送至 `origin/main`（见后续追加 Commit SHA）。Step 1 本地代码与单测（#125/#126/#127）全部完成，待 #128 Colab L4 实训。

- Commit SHA：`1acec1d` → `origin/main`（工作区干净）。
