---
id: verify_phase0_v4_showcase_and_local_tasting_085
title: Phase 0 v4 本地权重同步与全息流形直观品鉴套件
status: completed
priority: high
tags:
- phase0-v4
- eval
- muvera
- sonar
session: conversation://c4922229-f5b6-4e5a-b901-ece4521cd349
---

# Phase 0 v4 本地权重同步与全息流形直观品鉴套件

## 任务目标与背景
从本地挂载 Google Drive 只读同步最新 Phase 0 v4 检查点与对齐子句 Parquet 至本地 gitignore 目录，并构建 evals/verify_phase0_v4_showcase.py 与离线单测 tests/test_verify_phase0_v4_showcase.py，实测展示 6 师流形健康度、SLERP 测地线漫游、单向量 z_god MUVERA 层次解包与语序翻转透视、反字袋/跨语言盲测与下一句直觉（及可选冻结 SONAR 零样本吐字）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 本地同步与实测验证结论 (#085)
- **只读同步产物 (gitignore 目录)**:
  - `checkpoints/p0_v4/p0_v4_muvera_sonar_step_20000/` (13 项非优化器文件，从本地挂载 Google Drive 只读复制)
  - `data/Basic_ZH/chunked_mixed_omni_prefix20k.parquet` (前 20,000 条对齐子句，1.05 MB)
  - `embs_cache/hf_hub/models--cointegrated--SONAR_200_text_encoder` (本地离线 HF 缓存)
- **离线单元测试 (单次闭环)**:
  - `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_verify_phase0_v4_showcase.py` -> `Ran 5 tests in 4.513s — OK` (含 `#049` 零跳连拦截验证)
- **Apple MPS 实测品鉴 (`pool_size=2048`, `p0_v4_muvera_sonar_step_20000`, `45.61s`)**:
  - `PR = 127.71` (`raw=120.51`, `whitened=127.71`), `||z||_2 = 32.000 ± 0.000`
  - `6-Teacher ReconCos mean = 0.8598` (`bge=0.8861, qwen=0.8290, xiaobu=0.9679, youtu=0.7772, conan_v1=0.9695, sonar=0.7294`)
  - `MUVERA Unfold L1`: `Gate Acc = 99.97%`, `Active Cos = 0.9723`, `Pos MAE = 0.0184`
  - `MUVERA Unfold L2`: `Gate Acc = 99.99%`, `Active Cos = 0.9000`, `Pos MAE = 0.0152`
  - 语序翻转实测: Swap Pair #1 `cos=0.8291, max|Δpos|=0.470`, Pair #2 `cos=0.7492, max|Δpos|=0.404`, Pair #3 `cos=0.8712, max|Δpos|=0.176`
  - 跨语言盲测 (仅 SONAR): EN→ZH `z_cos = 0.5242~0.6621`；诚实局限：全局余弦在无 PAWS 反例下仍略偏高字面交换陷阱 (`margin -0.045~-0.148`)，但相比词袋基线 (`-0.387~-0.933`) 抗干扰显著，且结构位置变化完整保存在全息解包层中。

### 终局对比品鉴结论 (`p0_v4_muvera_sonar_step_42000`)
- **云盘训练进展确认**: Colab 笔记本 Cell 6 已跑至 `Epoch 3 | Step 43,840` (`LR=5.69e-05`)，云盘最新完整落盘定期存档为 `p0_v4_muvera_sonar_step_42000` (Epoch 2/第3轮末段，已只读同步至 `checkpoints/p0_v4/p0_v4_muvera_sonar_step_42000/`；注：云盘上 `p0_v4_muvera_sonar_best` 仍为早期 Cell 7 导出的 `step_4840` 紧急存档，尚未被重跑覆盖)。
- **`step_42000` 存储健康度 (`manifold_stats.pt`)**: `PR=156.10`, `mean_teacher_recon_cos=0.8898`, `sonar_recon_cos=0.8444`, `relational_spearman=0.9697`, `L1Cos=0.9815 (posMAE=0.0127)`, `L2Cos=0.9204 (posMAE=0.0094)`, `MidpointCos=0.9218`, `CloudTop1=0.9941`, `NextTop1=0.5547`, `AdjAUC=0.9291`。
- **Apple MPS 本地 2,048 句实时品鉴 (`evals/verify_phase0_v4_showcase.py`, 40.22s, exit 0)**:
  - `6-Teacher ReconCos mean = 0.8657` (`bge=0.8929, qwen=0.8356, xiaobu=0.9714, youtu=0.7851, conan_v1=0.9729, sonar=0.7365`)
  - `MUVERA Unfold L1`: `Gate Acc = 99.98%`, `Active Cos = 0.9766`, `Pos MAE = 0.0143`
  - `MUVERA Unfold L2`: `Gate Acc = 100.00%`, `Active Cos = 0.9056`, `Pos MAE = 0.0106`
  - 下一句直觉跃升: `Clause #2` 真下句 `#3` 排位从 `Rank=31` 跃升至 **`Rank=3`**（直接进入 Top-3，`cos=0.5447`）；`#475` `113 -> 95`；`#914` `162 -> 74`；`#1449` `30 -> 28`。
  - 语序翻转: Swap Pair #1 `max|Δpos|=0.494`, Pair #2 `max|Δpos|=0.403`, Pair #3 `max|Δpos|=0.169`；跨语言盲测 EN→ZH `0.6155 / 0.6821 / 0.5226`。

### `step_48000` 对比实测 (`p0_v4_muvera_sonar_step_48000`, Apple MPS 35.90s, N=2048)
- **Live Pool**: `PR = 125.49` (`raw=117.85`, `whitened=125.49`), `||z||_2 = 32.000 ± 0.000`
- **6-Teacher ReconCos**: `mean = 0.8668` (`bge=0.8936, qwen=0.8368, xiaobu=0.9717, youtu=0.7877, conan_v1=0.9732, sonar=0.7379`) — 6 位教师全部创三代新高
- **MUVERA Unfold**: `L1 Gate=99.98%, Cos=0.9771, PosMAE=0.0137` | `L2 Gate=100.00%, Cos=0.9062, PosMAE=0.0100`
- **SLERP 中点自洽**: Walk #1 `CycleCos=0.7260 / ReconCos=0.8775`, Walk #2 `0.8017 / 0.8847`, Walk #3 `0.7022 / 0.8591`
- **语序翻转 & 跨语言盲测**: Swap Pair #1 `max|Δpos|=0.501`, Pair #2 `max|Δpos|=0.408`, Pair #3 `max|Δpos|=0.170`; EN↔ZH `0.6211 / 0.6928 / 0.5380`
- **下一句直觉 (`next_clause_head.pt`)**: `#2` Rank=9 (`Top1` "当然可以"), `#475` Rank=81 (`113->95->81`), `#914` Rank=49 (`162->74->49`), `#1449` Rank=27 (`30->28->27`)

### 用户终局验收与关单 (`2026-12-02`)
- **正式定稿基线**: `p0_v4_muvera_sonar_step_48000` 经用户确认全项达标毕业（认可不在 P0 强推同话题反义句的 `#076` 物理边界原则）。
- **双轨验证凭证汇总**:
  1. 离线单测: `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_verify_phase0_v4_showcase.py` (`Ran 5 tests in 4.513s — OK`)
  2. 本地 Apple MPS 实测 (`step_20000 -> step_42000 -> step_48000`): `PR=125.49`, `6-Teacher ReconCos=0.8668`, `L1 Gate=99.98%/Cos=0.9771/PosMAE=0.0137`, `L2 Gate=100.00%/Cos=0.9062/PosMAE=0.0100`, `Midpoint ReconCos=0.8591~0.8847`
  3. 交付代码: [evals/verify_phase0_v4_showcase.py](file:///Users/kael/workbench/HollyShit/evals/verify_phase0_v4_showcase.py) 与 [tests/test_verify_phase0_v4_showcase.py](file:///Users/kael/workbench/HollyShit/tests/test_verify_phase0_v4_showcase.py)（本地工作区待按需提交推送）。
