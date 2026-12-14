---
id: batch6_30_plants_v2_ep20_081
title: Batch 6 批量生成 30 株 36F 植物（plant_0106–plant_0151）
status: completed
priority: high
tags:
- video36
- batch6
- colab
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Batch 6 批量生成 30 株 36F 植物（plant_0106–plant_0151）

## 任务目标与背景
使用 V2 ep20 显存常驻 Colab 流水线（kaelina + PVE Watchdog + 暗橄榄绿 QA 复核）批量生成 Batch 6 共 30 株 36F 植物（plant_0106–plant_0151），使 36F 高清资产库从 164 提升至 194 株。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证轨道 (Quality Verification)**:
  - **Gate 1 输入质检**: `30/30` 全部通过（`22 PASS / 8 WARN / 0 FAIL`），输入汇总图 `batch6_30_inputs.jpg` 确认纯白底 (`255.0`)、无裁切。
  - **Phase 3 推理与 MP4 校验**: Colab (`kaelina` L4 单机一气呵成) 生成并回传 `30/30` MP4（含 `plant_0141` 与 `plant_0147` 同卡 `seed=1024` 复跑过关，**全批 0 冻结帧**），全部完成 SHA256 与 `(49, 512, 512, 3)` 帧尺寸校验。
  - **暗橄榄绿 (`#6D674E`) 视觉与旋转方向复核**: 逐棵核验 4 视角大图（`batch6_olive_qa_part1.jpg`、`batch6_olive_qa_part2.jpg`）与缩放对比图（`batch6_keying_zoom.jpg`、`batch6_spin_zoom.jpg`），完成 3 项定点重切并通过二次看图验证（`batch6_fixed_qa.jpg`、`batch6_fixed_spin.jpg`）：
    - `plant_0109` (圆锥石头花): 切换 `--key-mode pockets` 消除枝杈间成片残留白底。
    - `plant_0120` (葱莲): 切换 `--key-mode strict_pockets` 完整保住白色花瓣不被镂空。
    - `plant_0124` (曲序香茅): 确认逆时针后应用 `--reverse-first-half` 纠正为顺时针旋转。
    - `plant_0151` (蘆莖樹蘭): 经 4 视角及 `f0..f10` 人工实测确认为真顺时针（排除 `likely_ccw_spin` 光流误报）。
  - **指标留痕说明**: `plant_0117` (景天树) 与 `plant_0136` (松叶菊) 视觉均稳固居中且顺时针旋转，因铺地枝条低于中心茎基保留 `FAIL: ['root_ry_drift']` 指标记录。
- **交付状态轨道 (Delivery Trace)**:
  - **PVE 同步与在线 Studio 验证**: `PVE_METAS=194`、`HD_440=194`、`LEGACY_220=0`；`http://172.16.51.19:18087/` (`studio_http=200`) 与 `:18088/` (`web_http=200`) 正常；`http://172.16.51.19:18087/api/video36/list` 返回 `qa_counts={'PASS': 150, 'WARN': 40, 'FAIL': 4, 'UNCHECKED': 0}` (`total=194`)。
  - **Colab 计费与资产安全**: `HOME=/root/.colab_profiles/kaelina colab status` 确认为 `No active sessions`（`Usage rate: 0.00/hr`，余额 `2226.77 CU`，本批消耗 `24.89 CU`）；受保护文件 `src/assets/plants/manifest.json`、`src/styles.css`、`tools/root_anchor_calibrator.py` 未被改动。
