---
id: batch8_30_plants_v2_ep20_087
title: Batch 8 批量生成 30 株 36F 植物（plant_0193–plant_0229）
status: completed
priority: high
tags:
- video36
- batch8
- colab
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Batch 8 批量生成 30 株 36F 植物（plant_0193–plant_0229）

## 任务目标与背景
使用 V2 ep20 显存常驻 Colab 流水线（kaelina + PVE Watchdog + 暗橄榄绿 QA 复核）批量生成 Batch 8 共 30 株 36F 植物（plant_0193–plant_0229），使 36F 高清资产库从 224 提升至 254 株。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **MP4 完整性与规格校验**：`uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python /Users/kael/.gemini/antigravity/brain/9d26d51e-f955-47d5-9543-cf820d764bd5/scratch/ingest_batch8_30.py` → `Verified 30/30 MP4 SHA256 + (49, 512, 512, 3) shapes cleanly.`
- **暗橄榄底（`#6D674E`）全量视觉质检与专项放大复核**：
  - 全量 4 角度图集：`batch8_olive_qa_part1.jpg` / `part2.jpg`；专项对比图：`batch8_keying_zoom.jpg`、`batch8_spin_zoom.jpg`、`batch8_fail_audit.jpg`。
  - **抠像保护修复（`--key-mode strict_pockets`）**：视觉确认 `pockets` 误伤白色花瓣/花兜后重切 `plant_0200`（银胶菊）、`plant_0211`（火絨草屬）、`plant_0216`（星草梅）、`plant_0220`（雪白兜蘭）；`plant_0226`（茉莉花）自动选中 `strict_pockets` 保留；`plant_0215`（石莲）保持 `pockets`。
  - **反转修复（`--reverse-first-half`）**：经 `f0..f10` 逐帧位移复核后确认反转并重切 `plant_0198`（紫葉狼尾草，`PASS`）、`plant_0217`（蘆薈，`PASS`）。
  - **自动 `FAIL` 项视觉复核**：`plant_0193`（马齿苋，匍匐灌木无中心主干）、`plant_0202`（葡萄瓮属，藤蔓摆幅略宽）、`plant_0212`（帝冠，宽幅悬崖盆景松）均为几何误报、视觉连续；`plant_0220`（雪白兜蘭）经 `strict_pockets` 重切后白花兜完整无缺。
  - **修复后二次验收**：`batch8_fixed_qa.jpg` 与 `batch8_fixed_spin.jpg` 确认 6 棵重切结果全部达标。
- **受保护文件检查**：`ls -la tools/root_anchor_calibrator.py src/styles.css src/assets/plants/manifest.json` 时间戳与大小均未改动。

### 2. 交付追踪（Delivery Trace）
- **Colab 算力与停机确认**：`kaelina` 账号 `psy-b8` 完成 `COLAB_BATCH_DRIVER_COMPLETE batch=batch8_30 verified=30/30`（`plant_0213` 自动 `seed=1024` 重试通过），`Usage rate: 0.00/hr`、`Active assignments: 0`、`No active sessions.`，余额 `1037.89 → 1022.12 CU`（本批耗费 **`15.77 CU`**）。
- **PVE 线上 Studio 状态**：已将 6 个重切后的 `src/assets/turntable_lab/<pid>_video36` 同步至 `Antigravity`；实测 `PVE_METAS: 254`、`HD_440: 254`、`LEGACY_220: 0`、`studio_http=200`、`web_http=200`、`/api/video36/list` 返回 `qa_counts={'PASS': 192, 'WARN': 53, 'FAIL': 9, 'UNCHECKED': 0}`。
- **剩余池进度**：383 棵总池中已交付 **254** 棵 `440px` 36F 资产，剩余 **129** 棵。
