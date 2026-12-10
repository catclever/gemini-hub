---
id: batch5_30_plants_v2_ep20_079
title: Batch 5 批量生成 30 株 36F 植物（plant_0070–plant_0105）
status: completed
priority: high
tags:
- batch-production
- video36
- qa-gate
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Batch 5 批量生成 30 株 36F 植物（plant_0070–plant_0105）

## 任务目标与背景
使用持久化 `--persistent-models` + 细高花梗门禁修复后的 `video36_qa_gate.py` 与 `kaelina` L4 在线生成 **Batch 5（30 株：`plant_0070`–`plant_0105`）** 36F `440px` 草图：
1. 零成本本地 `--prepare-local` + Gate 1 + 5×6 输入底图全检；
2. `kaelina` L4 `--persistent-models --auto-slice` 运行并核验停机至 `0.00/hr`；
3. 拉回 Mac 执行 SHA256 全校、暗橄榄（`#6D674E`）四视角审片 + `f0..f10` 局部放大复核抠图与旋向、重切微调，并验证 PVE Studio `/api/video36/list` 推进至 **164 株**。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证轨道 (Quality Verification)**:
  - **Gate 1 输入质检**: `30/30` 全部通过（`21 PASS / 9 WARN / 0 FAIL`），输入汇总图 `batch5_30_inputs.jpg` 确认纯白底 (`cmin=255.0`)、无裁切。
  - **Phase 3 推理与 MP4 校验**: Colab (`kaelina`) 生成并回传 `30/30` MP4（`15:36–19:49 UTC` 主批次 + `plant_0084`/`plant_0085` 2 棵补跑），全部完成 SHA256 与 `(49, 512, 512, 3)` 帧尺寸校验。
  - **暗橄榄绿 (`#6D674E`) 视觉与旋转方向复核**: 逐棵核验 4 视角大图与 `f0..f10`/`f0..f32` 缩放序列，完成 5 项精准重切修复：`plant_0072`、`plant_0089` 切换 `--key-mode pockets` 消除白窟窿，`plant_0082` 切换 `--key-mode strict_pockets` 保住马蹄莲白花，`plant_0080` 与补跑后的 `plant_0085` 应用 `--reverse-first-half` 纠正为顺时针旋转。
  - **异常如实记录 (28 株良好 + 2 株瑕疵留痕)**:
    - `plant_0072` (藍花丹): 视觉旋转顺滑且抠图干净，因垂枝低于中心木质茎基部（`ry_med_err_px=26.33`）保留指标 `FAIL: ['root_ry_drift']`。
    - `plant_0084` (臥牛/风吹盆景): 经 `seed=42/1024/2025` 多轮尝试仍存在 `ping_pong_reversal_180`（保留 `seed=1024` 版本，`FAIL`）。
    - `plant_0085` (毛报春): 经 `seed=2025` 补跑并反转纠正后脱离冻结（转正为顺时针，但 180° 处仍有株高收缩 `WARN: ['height_drift']`）。
- **交付状态轨道 (Delivery Trace)**:
  - **PVE 同步与在线 Studio 验证**: `PVE_METAS=164`、`HD_440=164`、`LEGACY_220=0`；`http://172.16.51.19:18087/` (`studio_http=200`) 与 `:18088/` (`web_http=200`) 正常；`http://127.16.51.19:18087/api/video36/list` 返回 `qa_counts={'PASS': 128, 'WARN': 34, 'FAIL': 2, 'UNCHECKED': 0}` (`total=164`)。
  - **Colab 计费与资产安全**: `HOME=/root/.colab_profiles/kaelina colab status` 确认为 `No active sessions`（`Usage rate: 0.00/hr`，余额 `2251.66 CU`，总计消耗约 `22.91 CU`）；受保护文件 `src/assets/plants/manifest.json`、`src/styles.css`、`tools/root_anchor_calibrator.py` 未被改动。
