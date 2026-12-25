---
id: train_phase4_v45_bilingual_coarse_left_brain_colab_120
title: Phase 4 v4.5 单权重双语粗意图左脑训练器与 Colab L4 精修
status: completed
priority: high
tags:
- phase4
- v45
- colab
- route_a
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 4 v4.5 单权重双语粗意图左脑训练器与 Colab L4 精修

## 任务目标与背景
Build and execute Phase 4 v4.5 Single-Weight Bilingual Coarse-Conditional Left Brain (merging Option 2 k=1024 precision rebalance + bilingual 28-36 char English phrase canvas `max_canvas_len=40` + boosted digit/acronym pointer copy + whole-word sampler).
- Warm-start from `#118` `phase4_v44_coarse_left_brain.safetensors` (zero shape changes; continuous Fourier pos features).
- Exact 50%/25%/25% mix: 50% clean (`CLEAN_K_PROBS={1024:0.70, 128:0.18, 64:0.12}` => 35% clean k=1024) + 25% calibrated degraded (ZH+EN) + 25% real Chinese v6 GTA reusing existing `p4_v44_gta_cache` on Drive (zero prep re-run).
- Balanced ZH/EN bilingual online beat sampler (`split_into_bilingual_micro_chunks`, `max_target_len=120`), `boost_alnum_ptr=True`, `ptr_loss_scale=1.5`, clean k=1024 `len_loss_weights=2.5` vs coarse `1.0`.
- 5-Gate eval (`training/phase4_v45_eval_suite.py`) adding English Whole-Word Phrase Gate (valid-word rate, Jabberwocky rate, BigramF1, RT_cos) + entity/digit exact recall.
- Run ~10k steps on Colab L4 (`catclever`, pure Python Drive REST v3, verify 0.00/hr stop).

Depends on: `bilingual_chunker_and_whole_word_simplex_sampler`.
Relevant KB: `kb/phase4_v44_coarse_left_brain_a1_118.md`, `kb/route_a_a05_v6_coarse_calibration_116.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 开发与启动进度
- **单测验证**：`/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest -v tests/test_phase4_v45_bilingual_trainer.py tests/test_phase4_v44_coarse_trainer.py` -> **7/7 PASS (`34.420s`, exit 0)**（3 项新 `v4.5` 测试 + 4 项 `v4.4` 回归）。
- **代码交付**：已推送至 `origin/main` @ `c6b21d6d20977ad8d79b2f168f75783f9a9bb7ec`。
- **PVE 托管启动**：`/root/colab_staging/_tasks/holly_p4_v45_bilingual_v1/driver_p4_v45.sh`（PID `2048370`, `catclever`, `A100 -> L4`, `BS=64x4 / 32x8`, `10,000` steps，复用 Drive 既有 `p4_v44_gta_cache`）。

## 验证结论
1. **质量与功能验证**：
   - 本地规范单测：`/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest -v tests/test_phase4_v45_bilingual_trainer.py tests/test_phase4_v44_coarse_trainer.py` -> **7/7 PASS (`34.420s`, exit 0)**。
   - Colab L4 (`gpu-l4-s-ut-asso1b0-1mdv1nocgf4qs`) 正式 `10,000` 步精修（`BS=32x8, eff_bs=256`, 耗时 `~4.8h`, 消耗 `13.26 CU`, `rc=0`，完成后已校验自动停机 `0.00/hr`, `Active assignments: 0`）：`clean_k128` (`RT=0.8800, SemR@1=0.9688`)、`clean_k64` (`RT=0.8122, SemR@1=0.9062`) 及 Gate 3 防坍缩 (`SwapWin=98.4%, CondSwap=100%, zero_mean R@1=0.0234`) 通过；英文短拍（`1. Set clear goals:`, `8, 12, 16, 24, 32.`）达 `100%`，并实证定位两大平台期瓶颈（无条件单权重精/粗 `LenMAE=1.24` 折中 + 36 槽纯字母并行 `EnValid=61.6%` 相位撞车），已沉淀至 KB 与 Graveyard 指导下一代 `P1.5` 可插拔词卡带 + `v4.6`。
2. **交付与环境流向**：代码推送于 `origin/main@c6b21d6d20977ad8d79b2f168f75783f9a9bb7ec`；最终权重与 5-Gate 报告落盘于 `gdrive_catclever:hollyshit/checkpoints/p4_v45_bilingual_coarse_left_brain/` 并同步回本地 `checkpoints/p4_v45_bilingual_coarse_left_brain/phase4_v45_bilingual_coarse_left_brain.safetensors` (`281M`)。
