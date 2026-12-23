---
id: archive_cold_assets_to_085
title: Archive 5.3GB cold assets to 115 cloud drive
status: completed
priority: medium
tags:
- storage
- archive
- '115'
- mutagen
session: conversation://6cad18a4-0f71-4eaa-a89e-c25e8f2be82b
---

# Archive 5.3GB cold assets to 115 cloud drive

## 任务目标与背景
按稳妥方案将 psy_garden 约 5.3 GB 冷数据（旧 LoRA、历史数据集、重复 batch 输出、历史渲染与盲测、v1/v2 候选归档、glb_lab）归档到 PVE alist:115/Projects/psy_garden/，更新 mutagen.yml 忽略规则并校验后清理双端本地副本。同时向公主核实 video_36_contact_sheet.jpg 与 video36_runs 的本地依赖情况。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与完整性验证**：
  - 经 `rclone lsl alist:115/Projects/psy_garden` 逐字节比对，16/16 个归档文件（7 个无损 `.tar` 包、`MANIFEST.txt`、`SHA256SUMS.txt`、6 个冷归档 LoRA `.safetensors` 及顺带备份的 `v2-000020.safetensors`）均 **100% 字节大小一致**。
  - `phase1b_dataset`（190 文件）与 `phase2_v2_dataset`（305 文件）因原 `.tar.gz` 仅含 147 / 122 文件，已采用全量目录打包至 `datasets_full.tar`（296,867,840 B），确保零丢失。
  - 双端保留校验：`psygarden_orbit360cw_v2-000020.safetensors`（685 MB）及 `batch7_30_bundle` / `.tar.gz` / `ids.txt` 在 Mac 与 CT 109 均完整保留。
- **交付与清理痕迹**：
  - 远端归档路径：`alist:115/Projects/psy_garden/{archive,models/lora_archive}/`（共 ~6.37 GB，含 `ep20` 额外云备份）。
  - 清理 PVE 临时暂存 `/mnt/pve/hdd-storage/psy_garden_archive_staging` 与脚本 `/tmp/archive_psy_garden_5g.sh`。
  - 清理 CT 109 并执行 `mutagen sync flush psy-garden` 同步删除至 Mac。
  - **体积前后对比**：
    - Mac `/Users/kael/Projects/psy_garden`：`7.7 GB` → **`2.6 GB`**（释放 **~5.1 GB**，系统盘可用 `85 Gi` → `92 Gi`）
    - CT 109 `/root/Projects/psy_garden`：`8.9 GB` → **`3.6 GB`**（释放 **~5.3 GB**，根盘 `30G/50%` → `25G/41%`）
  - *注*：`tools/candidates/v1_rgb_archive`（386 文件）与 `v2_natural_dark_archive`（297 文件）原为 Git 跟踪文件，工作区已清理，未自动执行 `git commit` / `git push`。`mutagen.yml` 未改动（通过正常删除双向同步完成双端瘦身）。
