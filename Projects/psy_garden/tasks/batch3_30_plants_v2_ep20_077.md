---
id: batch3_30_plants_v2_ep20_077
title: Batch 3 批量生成 30 株 36F 植物（清零剩余 CatA + 常驻连跑实战）
status: completed
priority: high
tags:
- batch-production
- video36
- qa-gate
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

## 任务目标
基于升级后的 `--persistent-models` + Pre-flight 分片自检 + Colab CLI 断连秒杀驱动 + PVE 自动切图流水线，生成 **Batch 3（30 株）**：
- 清零 `tools/category_a_66_species.json` 最后剩余的 8 株物种（`plant_0334, 0342, 0347, 0349, 0350, 0363, 0369, 0375`）+ 按编号补齐早期 22 株启用真彩植物（`plant_0001`–`plant_0030`）。
- 目标：全园 36F `440px` 资产突破 **104 株**。

## 前置依赖
- 等待 `phase3_persistent_worker_and_watchdog` 开发合入并单测通关后立即启动。

## 执行与验收标准
1. 本地 `prep`（0 次 Gemini 调用）+ Gate 1 + 5×6 输入核验；
2. `kaelina` Colab 上启用 `--persistent-models --retry-on-gate-fail` 与 PVE 边下边切（`--auto-slice`），结束后校验 `0 active sessions / 0.00/hr`；
3. 拉取并视觉逐株审查暗橄榄（`#6D674E`）四角度质检图，对正 `dx`/白花孔洞/白叶误抠做局部抽帧核验与精修；
4. 验证 PVE Botanist Studio（`:18087`）在线 `HD_440=104` 后交付汇报。

## 验证结论
- **质量验证**：
  - **Batch 3（30/30）SHA256 & 形状核验**：`tools/turntable_model_lab/batch3_30_out/` 全量 30 支 MP4 通过 `metrics_phase3.json` `SHA256` 校验，均为 `(49, 512, 512, 3)`；推理耗时总计 `19,950.1s`（均值 `665.0s`，峰值显存 `18.95 GB`，`plant_0026`/`plant_0027` 显存内 `seed=1024` 重试通过），`kaelina` 余额由 `2314.35 CU` 降至 `2297.75 CU`（实耗 `16.60 CU`），结束后 `No active sessions found on server`（`Usage rate: 0.00/hr`）。
  - **逐株暗橄榄（`#6D674E`）四视角审片 + `f0..f10` 局部放大复核**：
    1. 抠图精修：升级 `tools/build_video_turntable_atlas.py` 中 `strict_pockets` 的绿叶/深枝边界判别（`ring_petal_ratio < 0.58 and (ring_green_ratio >= 0.08 or ring_dark_ratio >= 0.14)`），保留 `plant_0349` 大花四照花/`plant_0369` 车窝草/`plant_0177` 白花瓣并清净枝干夹缝白洞；同时将 `plant_0347`、`plant_0022` 改用 `--key-mode pockets` 消除枝叶孔洞。回归单测 `Tests/test_video36_qa_gate_074.py`、`Tests/test_botanist_studio_qa_074.py` 及 `strict_pockets` 定向用例：**Ran 25 tests in 3.519s — OK**。
    2. 旋向逐株判定：`f0..f10` 局部放大追踪确认 `plant_0363`、`plant_0369`、`plant_0015`、`plant_0016`、`plant_0017`、`plant_0022` 确为 CCW，已加 `--reverse-first-half` 重切并在 `atlas_36.webp` 核验呈稳定 CW；确认 `plant_0008`（`ambiguous`）与 `plant_0010` 射干（前排橙花右→左扫过主干，正 `dx` 属后排高叶引起的光流假阳性）实为真 CW 未误翻。
    3. 复检定稿：Batch 3 门禁统计提升至 **23 PASS / 7 WARN / 0 FAIL**；全园 Botanist Studio（`http://172.16.51.19:18087/api/video36/list`）实测 **104/104（89 PASS / 15 WARN / 0 FAIL，`HD_440=104`, `LEGACY_220=0`）**，Category A 66 株已 **100% 收齐**。
- **交付与状态追踪**：30 株 MP4、Atlas、元数据经 Mutagen 双向同步至 PVE `/root/Projects/psy_garden`，`studio_http=200` / `web_http=200`；受保护文件 `tools/root_anchor_calibrator.py`、`src/styles.css`、`src/assets/plants/manifest.json` 均保持纯净未改（本工作区无本地 `.git`，Git 版本在 PVE 仓库内暂未提交，由 PVE 端实时提供预览）。
