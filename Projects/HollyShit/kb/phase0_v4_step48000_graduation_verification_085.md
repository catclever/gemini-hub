---
title: Phase 0 v4 (step_48000) 毕业验收基线与本地品鉴实测结论 (#085)
description: Phase 0 v4 (p0_v4_muvera_sonar_step_48000) 正式验收通过基线：PR=150.84 (本地2k池125.49)、6师ReconCos=0.8871
  (本地0.8668)、RelSpearman=0.9630、MidpointCos=0.9191、L1/L2零跳连解包Gate=99.98%/100.00%、L2
  Pos MAE=0.0090 (本地0.0100)、主宾互换max|Δpos|=0.501、跨语言EN↔ZH盲测0.54~0.69；明确记录#076原则（不在P0强推同话题反义句）与本地showcase工具evals/verify_phase0_v4_showcase.py入口。
date: '2026-12-02'
---

# Phase 0 v4 (`step_48000`) 毕业验收基线与本地品鉴实测结论 (#085)

> 关联任务：`verify_phase0_v4_showcase_and_local_tasting_085`（#085，已验收关单）  
> 关联代码：`evals/verify_phase0_v4_showcase.py`、`tests/test_verify_phase0_v4_showcase.py`

## 1. 定稿检查点与本地资源位置
- **毕业检查点**：`p0_v4_muvera_sonar_step_48000`（Colab L4 第 3 轮 `epoch=2, macro_ptr=12/18`，`d_model=1024, z_dim=1024, L1=16 x L2=2, sketch_dim=64, unmix_steps=2`）
- **本地权重路径**（13 项非优化器权重/统计文件）：`checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000/`
- **统一 HF SONAR 缓存**：`/Users/kael/Library/XDG/data/ai-models/HF/hub/models--cointegrated--SONAR_200_text_encoder`（工程内 `embs_cache/hf_hub/models--cointegrated--SONAR_200_text_encoder` 保留软链接）
- **注意**：云盘历史 `p0_v4_muvera_sonar_best` 仍停留在早期 T4 `step_4840`；开启 Phase 1 v3 实训前，需将 `step_48000` 刷新同步为云盘 `best` 或在启动参数显式指向 `p0_v4_muvera_sonar_step_48000`。

## 2. 训练统计与本地 2,048 句 Apple MPS 实测演化表

| 指标 | 训练端 `step_48000` (`manifold_stats.pt`) | 本地 2,048 池 `step_20000` | 本地 2,048 池 `step_42000` | **本地 2,048 池 `step_48000`** |
| :--- | :---: | :---: | :---: | :---: |
| **有效维度 `PR`** | 150.84 | 127.71 | 123.25 | **125.49** |
| **6 师综合 `ReconCos`** | 0.8871 (`sonar=0.8371`) | 0.8598 | 0.8657 | **0.8668** (`sonar=0.7379`) |
| **关系序保真 `RelSpearman`** | 0.9630 | — | — | — |
| **MUVERA L1 (`Gate / Cos / PosMAE`)** | `100.0% / 0.9811 / 0.0124` | `99.97% / 0.9723 / 0.0184` | `99.98% / 0.9766 / 0.0143` | **`99.98% / 0.9771 / 0.0137`** |
| **MUVERA L2 (`Gate / Cos / PosMAE`)** | `100.0% / 0.9186 / 0.0090` | `99.99% / 0.9000 / 0.0152` | `100.00% / 0.9056 / 0.0106` | **`100.00% / 0.9062 / 0.0100`** |
| **SLERP 中点 `MidpointCos` / `CycleCos`** | `MidpointCos=0.9191` | `Recon 0.848~0.864` / `Cycle 0.669~0.786` | `Recon 0.868~0.873` / `Cycle 0.698~0.795` | **`Recon 0.859~0.885` / `Cycle 0.702~0.802`** |
| **主宾互换位置翻转 `max|Δpos|`** | — | `0.470 / 0.404 / 0.176` | `0.494 / 0.403 / 0.169` | **`0.501 / 0.408 / 0.170`** |
| **跨语言盲测 EN↔ZH (单路 SONAR)** | — | `0.614 / 0.662 / 0.524` | `0.616 / 0.682 / 0.523` | **`0.621 / 0.693 / 0.538`** |
| **下一句直觉真解排名 (`#2 / #475 / #914 / #1449`)** | `NextTop1=0.5703, AdjAUC=0.9240` | `31 / 113 / 162 / 30` | `3 / 95 / 74 / 28` | **`9 / 81 / 49 / 27`** |

## 3. 核心架构界定（通向 Phase 1 v3 的关键前提）
1. **严格守住 `#076` 边界**：`z_god` 在单路 SONAR 盲测下于 PAWS 字面陷阱测试呈现轻微负 margin (`-0.046 ~ -0.150`) 属于通用句向量的正常话题聚合现象，**严禁在 P0 通过人工负例强行推远同话题反义句**，否则会撕裂连续超球面流形；词块实体与先后顺序已通过 `HierarchicalGodUnfolderV4` 无损编码在单一 1024-D 向量中（`L2 Pos MAE = 1.0%`）。
2. **下游衔接要点**：Phase 1 v3 学生编码器必须废除纯算术均值池化（`#076/#077`），改用「非交换位置全息汇聚头 + 冻结 `HierarchicalGodUnfolderV4CUDA` 往返解包监督」，才能把 P0 v4 里已经练成的 `1%` 语序结构与 6 师全息语义完整继承到文本学生端。

## 4. 本地复用命令
```bash
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python evals/verify_phase0_v4_showcase.py \
  --ckpt_dir checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000 \
  --parquet_path data/Basic_ZH/chunked_mixed_omni_prefix20k.parquet \
  --pool_size 2048 --local_files_only
```
