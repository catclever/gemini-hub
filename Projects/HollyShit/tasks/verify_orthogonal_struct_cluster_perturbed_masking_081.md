---
id: verify_orthogonal_struct_cluster_perturbed_masking_081
title: 1024-D 正交结构聚类头与竞争软聚类池化器后训练验证（RoBERTa 单字掩码牵连图监督）
status: completed
priority: high
tags:
- verification
- phase1
- post-training
- structural-clustering
session: conversation://c4922229-f5b6-4e5a-b901-ece4521cd349
---

# 1024-D 正交结构聚类头与竞争软聚类池化器后训练验证（RoBERTa 单字掩码牵连图监督）

## 任务目标与背景
零下载、零修改仓库源码，在 scratch/struct_cluster_verify_081/ 对比基于现有 P1 v2 step_16000 的两档后训练：档 1（完全冻结 P1 + 1024-D 正交结构聚类头与 K=4 Slot Attention 池化器）vs 档 2（放开 P1 顶层 2 层 L4-L5 + final_ln，带 32-D h_sub 与原 z_god 双保真锚定）。监督信号采用本地缓存 hfl/chinese-roberta-wwm-ext 纯单字 1-to-1 Perturbed Masking 牵连矩阵（1,200 训练句 + 200 未见验证句），在未见自然句、12 条复杂被/把字句及用户指定示例句上验证跨距结构聚类与保真度。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量验证（严格离线零下载 `HF_HUB_OFFLINE=1`，零改动仓库文件）：
  1. 沙盒空跑：`verify_081.py --dry_run --device cpu --steps 60 --batch_size 16`，exit 0（`18.3s`），`leaked_probe_sentences=0`、`val_train_overlap=0`、`||W_eff @ W_char.T||_F <= 9.31e-07`。
  2. 主窗口 MPS 全量实跑：`/Users/kael/workbench/HollyShit/.venv/bin/python /Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_cluster_verify_081/verify_081.py --out_dir /Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_cluster_verify_081 --device mps --steps 1000 --batch_size 32`，exit 0（`262.6s`；RoBERTa `1418` 句 Perturbed Masking `61.3s`，`Arm 1` `72.6s`，`Arm 2` `122.6s`）。
  3. 关键实测指标（200 未见自然句 + 12 复杂句）：
     - `Arm 0` (`full_1024 / h_perp`)：Spearman sym `0.3031 / 0.3083`、跨距倒挂胜率 `0.266 / 0.281`、被动长距 `1/8`、把字 `4/4`（总 `5/12`）。
     - `Arm 1`（档 1 冻结 P1）：Spearman sym/dir `0.6139 / 0.5617`、跨距倒挂胜率 `0.432 (60/139)`、Slot 模块度 `+0.0596` (`4.00` 活跃槽)、被动 `8/8 [+0.121]`、把字 `1/4`（总 `9/12`）、`||W_eff @ W_char.T||_F = 9.482e-07`。
     - `Arm 2`（档 2 放开顶层 2 层）：Spearman sym/dir `0.6411 / 0.5733`、跨距倒挂胜率 `0.410 (57/139)`、被动 `8/8 [+0.099]`、把字 `4/4 [+0.097]`（总 `12/12` sym / `10/12` dir）、`||W_eff @ W_char.T||_F = 9.605e-07`；未见句双保真 `h_sub cos = 0.999369`（min `0.981711`）、`z_god cos = 0.998856`（min `0.998111`）。
- 交付：纯实验验证（[verify_081.py](file:///Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_cluster_verify_081/verify_081.py)、[report_081.md](file:///Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_cluster_verify_081/report_081.md)），零改动 `/Users/kael/workbench/HollyShit` 源码（`git status` 未改任何追踪文件），结论已归档 `kb/orthogonal_struct_cluster_posttrain_verification_081.md`。
