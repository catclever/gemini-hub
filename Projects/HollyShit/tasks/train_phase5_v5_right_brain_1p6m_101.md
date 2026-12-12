---
id: train_phase5_v5_right_brain_1p6m_101
title: Phase 5 v5 纯 z_god 双速右脑 1.6M 全量 100k 正式训练管线构建与 Colab 启动
status: active
priority: high
tags:
- phase5
- v5
- 1p6m
- training
- colab
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v5 纯 z_god 双速右脑 1.6M 全量 100k 正式训练管线构建与 Colab 启动

## 任务目标与背景
构建并启动 Phase 5 v5 纯 `z_god` 双速右脑 (`DualRateMambaPlannerV5`: `d_mamba=768, cond_dim=768, 4+4+4 layers, K=4 modes, Principal-128`) 1.6M 全量 `100,000` 步正式训练管线，无缝对接冻结 `#098` 100k `SimplexFlowBrocaV43` (`phase4_v43_simplex_1p6m.safetensors`) 与冻结 Phase 1 v3 (`charencoder_pt_v3_best`)：
1. 加固 `AdaLNFlowResBlockV5` (`0.5*tanh` 有界缩放 + `sigmoid` 残差门控) 与 `ClauseMambaBlockV5` (`dt` 限幅)，新增 `load_phase5_v5_right_brain` `.safetensors` 生产加载器（参考 `kb/phase4_v43_simplex_1p6m_graduation_098.md`、`kb/phase5_v5_pure_zgod_right_brain_exploration_099.md`、`kb/pytorch_amp_fp16_and_mps_layernorm_gotchas.md`）。
2. 新建 `training/train_phase5_v5_right_brain_cuda.py` 与 `tests/test_train_phase5_v5_right_brain.py`：支持 `omni_knowledge_corpus.jsonl` + 20% `corpus_planb_50k.jsonl` 严格 Val-1000 去重、多句 (`S=1..4`) 多拍 (`<=12 token`) 在线采样、扁平有效行 BF16 P1 v3 在线编码、锁定 `#098` `g_mean/g_std` + `float64` `Principal-128` 基底缓存、`scheduled_cavity_rollout_prob=0.30`、`save_every=500` 滚动断点、`10k/25k/50k/75k/100k` 真实 `#098` 左脑双脑闭环里程碑评测及统一 `.safetensors` 导出。
3. 提交推送 `#100` + `#101` 至 `origin/main`，并通过 `colab` 子代理在 PVE 启动 `100,000` 步 Colab 无人值守训练守护（Drive 输出 `gdrive_catclever:hollyshit/checkpoints/p5_v5_right_brain_1p6m/`）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
