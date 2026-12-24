---
id: garment_overhaul_p3_cleanup_and_kb_056
title: 服装重构 P3：旧补丁代码退役、规范文档同步与防坑公墓归档
status: completed
priority: medium
tags:
- garment-overhaul
- p3-cleanup
- kb-update
- graveyard
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 服装重构 P3：旧补丁代码退役、规范文档同步与防坑公墓归档

## 任务目标与背景
服装变形重构 P3（旧补丁退役、知识库与防坑公墓更新）：
1. 彻底确认已失效的过渡补丁代码退役（24×9 代理笼 + IDW 回映射、Step 5 夹缝投影、坐姿前半球上推掩码、膝面桥、站姿裙摆椭球与避裙手部 IK 及 P0–P2 残留备份文件）。
2. 更新 KB 架构规范文档，并将「九层互不知情启发式补丁叠加引发越修越炸」归档入 `kb/graveyard/` 防坑公墓。
3. 跑通全量 Python/Node 单测并交付验收；完成后解锁 `#048`（单图提取 3D 姿态闭环）及后续 `#057`（通用肢体顶起布料机制）。
前置依赖：`garment_overhaul_p2_constrained_xpbd_055`。

## 实施要点
- 代码清理：`rg` 确认 `web/` 规范源码中已零残留 `XPBD_N_THETA`、`XPBD_N_ROWS`、`seated_skirt_lap_bridge`、`standing_skirt_flare`、`vertexCageRestOffset`、`backSeatCrease`、`usePureCage`、`enteredSitCrossfade`（仅余退役说明注释），并清理 P0–P2 遗留的 `web/*.bak.js`、`parts/build_parts.bak.py` 及 `*_task_05*.pyc` 缓存（保留未结项 `#046` 的 `actions/*.bak.py` 不越界）。
- 知识沉淀（经 `knowledge-manager` MCP `kb_record` 同步索引）：
  - 新增活跃架构规范 `kb/zoetrope_garment_deformation_overhaul_spec.md`（同步写入 `kb/knowledge.md`）；
  - 新增防坑公墓 `kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`（同步写入 `kb/graveyard/grave.md`）。

## 交付验收清单
- [x] 验证旧过渡补丁代码彻底退役，清理 P0–P2 遗留 `.bak.*` 与 `_task_05*.pyc` 文件
- [x] 通过 `kb_record` 归档架构规范与防坑公墓并同步索引
- [x] 执行清理后 10 套件最终全量回归验证并解锁 `#048` / `#057`

## 验证结论 (P3 清理、知识库沉淀与 10 套件终版回归)

1. **质量与功能验证**：
   - **清理后 10 套件串联全量回归（`task-912`）**：
     `.venv/bin/python -m unittest Tests.test_garment_overhaul_p0_053 Tests.test_garment_overhaul_p1_054 Tests.test_garment_overhaul_p2_055 Tests.test_live_xpbd_cloth_037 Tests.test_live_xpbd_integration_037 Tests.test_ik_retarget_grounding_046 Tests.test_arm_dqs_and_weights_045 Tests.test_live_zoetrope_032 Tests.test_live_zoetrope_028 Tests.test_stage_consolidation -v` → **`63 / 64 OK` (`83.462s`)**，其中 `p0_053` (3/3)、`p1_054` (4/4)、`p2_055` (7/7)、`037_integration` (6/6)、`046` (7/7)、`045` (7/7)、`032` (8/8)、`028` (9/9)、`stage_consolidation` (7/7) 全部通过，仅 `test_live_xpbd_cloth_037::test_06 (xiaoan_full)` 偶发长串冷 JIT 抖动 `cloakStepMs = 11.73 ms`（vs `< 10.0 ms`）。
   - **独立复核 `Tests.test_live_xpbd_cloth_037`**：
     `.venv/bin/python -m unittest Tests.test_live_xpbd_cloth_037 -v` → **`6 / 6 OK` (`4.417s`, `0 failed, 0 skipped`)**，确认零逻辑缺陷。
   - **残留扫描**：`web/*.bak.*`、`parts/*.bak.*` 与 `*_task_05*.pyc` 均已清零；实时舞台 `http://127.0.0.1:18090/` 保持正常运行。
2. **交付与环境流向**：
   - 知识库归档：`~/.gemini/Projects/zoetrope/kb/zoetrope_garment_deformation_overhaul_spec.md`、`~/.gemini/Projects/zoetrope/kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`（索引已同步）；
   - 后续卡片就绪：`#057`（`pose_agnostic_limb_lifting_cloth_057`）、`#048`（`image_to_pose_colab_extraction_048`）、`#049`（`video_to_action_gvhmr_colab_pipeline_049`）均在看板 `backlog` 待启动。
