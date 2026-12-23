---
id: batch7_30_plants_v2_ep20_083
title: Batch 7 批量生成 30 株 36F 植物（plant_0152–plant_0192）
status: completed
priority: high
tags:
- video36
- batch7
- colab
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Batch 7 批量生成 30 株 36F 植物（plant_0152–plant_0192）

## 任务目标与背景
使用 V2 ep20 显存常驻 Colab 流水线（kaelina + PVE Watchdog + 暗橄榄绿 QA 复核）批量生成 Batch 7 共 30 株 36F 植物（plant_0152–plant_0192），使 36F 高清资产库从 194 提升至 224 株。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 暂停交接说明
- 因 PVE 侧出网访问 `colab.research.google.com` 出现 `TLS connect error: error:0A000126:SSL routines::unexpected eof while reading`，Batch 7 未能申请到 GPU、推理尚未开始（`0/30`，未占用任何 Colab 算力与计费）。
- 已按公主指令终止 PVE 常驻驱动（`NO_DRIVER`），并保留已就绪的本地 Gate 1 质检（`25 PASS / 5 WARN / 0 FAIL`）、[batch7_30_bundle.tar.gz](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/batch7_30_bundle.tar.gz) 及 PVE `/root/colab_staging/batch7_30_run/`。待 PVE 出网 TLS 恢复且刷新 `kaelina` OAuth（如有需要）后可直接发车。

## 验证结论
- **质量验证轨道 (Quality Verification)**:
  - **Gate 1 输入质检**: `30/30` 全部通过（`25 PASS / 5 WARN / 0 FAIL`），输入汇总图 `batch7_30_inputs.jpg` 确认纯白底 (`255.0`)、无裁切。
  - **Phase 3 推理与 MP4 校验**: Colab (`kaelina` L4 单机一气呵成) 生成并回传 `30/30` MP4（含 `plant_0157` 同卡 `seed=1024` 复跑过关 `gate2=PASS`），全部完成 SHA256 与 `(49, 512, 512, 3)` 帧尺寸校验。
  - **暗橄榄绿 (`#6D674E`) 视觉与旋转方向复核**: 逐棵核验 4 视角大图（`batch7_olive_qa_part1.jpg`、`batch7_olive_qa_part2.jpg`）与缩放对比图（`batch7_keying_zoom.jpg`、`batch7_spin_zoom.jpg`、`batch7_fail_audit.jpg`），完成 4 项定点重切并通过二次看图验证（`batch7_fixed_qa.jpg`、`batch7_fixed_spin.jpg`）：
    - `plant_0168` (安古蘭_(蘭花)): 切换 `--key-mode strict_pockets` 完整保住奶油白花瓣不被镂空。
    - `plant_0166` (光果苏铁) & `plant_0188` (苏铁属): 切换 `--key-mode pockets` 消除羽叶间残留白底。
    - `plant_0159` (袋鼠爪花): 确认逆时针后应用 `--reverse-first-half` 纠正为顺时针旋转（`net_dx=-68.73`）。
    - `plant_0165/0185/0186/0188/0174/0164/0192`: 经 `f0..f10` 人工实测均为真顺时针（排除光流误报）。
  - **指标留痕说明**: `plant_0161` (梵天拖鞋蘭) 视觉上实际完成 360° 旋转（两朵花瓣在 `f0..f32` 平滑交叉换位），因纤细花茎像素占比低（`med_diff=4.43`）且基部叶片微摆（`rx=6.7px`），保留 `FAIL: ['root_rx_wobble', 'static_or_frozen_video']` 门禁记录。
- **交付状态轨道 (Delivery Trace)**:
  - **PVE 同步与在线 Studio 验证**: `PVE_METAS=224`、`HD_440=224`、`LEGACY_220=0`；`http://172.16.51.19:18087/` (`studio_http=200`) 与 `:18088/` (`web_http=200`) 正常；`http://127.0.0.1:18087/api/video36/list` 返回 `qa_counts={'PASS': 174, 'WARN': 45, 'FAIL': 5, 'UNCHECKED': 0}` (`total=224`)。
  - **Colab 计费与资产安全**: `HOME=/root/.colab_profiles/kaelina colab status` 确认为 `No active sessions`（`Usage rate: 0.00/hr`，余额 `1037.89 CU`，本批消耗约 `15.45 CU`）；受保护文件 `src/assets/plants/manifest.json`、`src/styles.css`、`tools/root_anchor_calibrator.py` 未被改动。
