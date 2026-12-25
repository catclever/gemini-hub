---
id: garment_fit_profile_and_tapered_capsule_pushout_066
title: 服装统一贴合分档（GarmentFitProfile）与锥形胶囊 GPU 防发胖重构
status: completed
priority: high
tags:
- garment
- fit-profile
- gpu-pushout
- live2.0
- legwear
session: conversation://d76635df-e61f-4222-b979-ff258b1a838b
---

# 服装统一贴合分档（GarmentFitProfile）与锥形胶囊 GPU 防发胖重构

## 任务目标与背景
落地服装层统一贴合/弹力分档（模块 1）与 GPU 锥形胶囊防发胖重构（模块 2），彻底消除过膝袜及紧身衣物（内衣裤、手套、短裤、长裤等）在双角色上的静/动态无端膨胀：
1. 在 parts/part_spec.py 定义 4 档 GarmentFitProfile 单一事实源（second_skin_elastic / fitted_knit / tailored_structured / draped_loose），贯通 build_parts.py、state_engine.py、export_live_assets.py 与 live_parts_index.json；将 legwear_overknee_socks 腿筒由 extract_polar_ring(±18mm max) 改为 _build_live_body_shell 贴肤克隆（~1.4-1.8mm 紧身薄壳），并收紧 second_skin_elastic 基底余量；
2. 修复 web/live_cloth_xpbd.js 与 web/live_gbuffer.js 运行时 GPU 外推：移除大腿/小腿硬编码大半径保底、剔除臀部点对大腿胶囊 rStart 的污染、将等宽椭球外推升级为真实锥形胶囊，并按 fit_profile 分流（second_skin_elastic 在穿戴态 morphActivity==0 免除粗暴外推，随滑落/褪下平滑介入）；
3. 重导出双角色（xiaoan_full & kaelina_curvy）受影响 Live 2.0 资产（保留 anime_head_3d 索引），完成自动化单测与 Chrome 实机对比视觉验收（模块 3 实时压肉微凹延后另行讨论设计）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实测数据、单测与无头 Chrome 视觉回归）
- **模块 1 · 统一 `GarmentFitProfile` 贴合分档与过膝袜贴肤重建**：
  - `parts/part_spec.py` 新增 4 档单一事实源 `GARMENT_FIT_PROFILES`（`second_skin_elastic` / `fitted_knit` / `tailored_structured` / `draped_loose`）与 `get_garment_fit_profile(layer_id, part_id)`；
  - `parts/build_parts.py` 将 `legwear_overknee_socks` 腿筒由 `extract_polar_ring(±18mm max)` 升级为无缝贴肤克隆薄壳（`1.6 mm` 目标 + `0.35 mm` SUBSURF 微缩补偿 + `+0.45 mm` 精致袜口边缘，保留完整蕾丝袜口 UV 映射与 5 项滑落形态键）；
  - `garments/state_engine.py` + `garments/export_live_assets.py` 接入 `second_skin_elastic` 基底余量（`1.5 mm`）与 3-pass 后细分保护（`1.0 mm`），并将 `fit_profile` / `gpu_pushout_mode` / `gpu_pushout_scale` 同步写入 `assets/live_parts/live_parts_index.json` 全部 19/19 服装部件（双角色均完整保留 `anime_head_3d` 与小安 `anime_head_scale: 1.09`）。
  - **静态过膝袜实测贴肤间隙（Before -> After）**：
    - `xiaoan_full`：平均表面间隙 `~5.7 mm -> 1.57 mm`（小腿中段 `+5.10 -> +1.04 mm/侧`、膝盖 `+5.90 -> +1.83 mm/侧`、脚踝 `+5.30 -> +2.07 mm/侧`、大腿含袜口 `+6.60 -> +3.24 mm/侧`）；
    - `kaelina_curvy`：平均表面间隙 `~5.9 mm -> 1.56 mm`（小腿中段 `+4.70 -> +1.80 mm/侧`、膝盖 `+6.70 -> +2.21 mm/侧`、大腿含袜口 `+6.50 -> +2.60 mm/侧`）。
- **模块 2 · GPU 真实锥形胶囊与贴合档位分流**：
  - `web/live_cloth_xpbd.js` 清除大腿/小腿硬编码大半径保底、剔除臀部干扰点（`gpuTMin=0.18` + `p25` 内切半径）并零 GC 打包 14 根真实锥形胶囊；`web/live_gbuffer.js` Pass 0 与 `pickLayerAtStageUv` 同步升级为 `u_bodyCapsuleA/B[14]` + `u_gpuPushoutParams`（零新增纹理采样器，紧身弹力层穿戴态 `morphActivity=0` 精确 `0.000 mm` 外推，滑落/半褪按 `smoothstep(0.01, 0.15, u_morphActivity)` 平滑介入）。
  - **运行时站姿 GPU 胖推实测（Before -> After）**：
    - `legwear_overknee_socks`：`40.7 mm (6584v) -> 0.0 mm (0v)`（小安）/ `36.7 mm (5875v) -> 0.0 mm (0v)`（公主）；
    - `underwear_brief`：`62.7 mm -> 0.0 mm` / `85.3 mm -> 0.0 mm`；
    - `gloves_fingerless`：`23.5 mm -> 0.0 mm` / `25.8 mm -> 0.0 mm`；
    - `bottom_shorts`：`1827v -> 134v (-93%)` / `56.1 mm -> 0.0 mm`；`bottom_trousers`：`1881v -> 142v (-92%)` / `56.1 mm -> 0.1 mm`。
- **自动化单测（复用 dev 沙盒单次运行证据）**：
  - `py_compile` + `node --check` 全部通过；
  - 合并 61 项单测套件（`test_garment_fit_and_tapered_capsule_066`、`test_xiaoan_head_scale_047`、`test_live_zoetrope_032`、`test_cascade_shell_clearance_030`、`test_live_assets_exporter`、`test_live_xpbd_cloth_037`、`test_live_xpbd_integration_037`、`test_cloth_pose_restraint_065`、`test_arm_dqs_and_weights_045`）**61/61 PASS**（`17.178s`），另 `test_garment_overhaul_p0_053/p1_054/p2_055` 100% PASS。
- **无头 Chrome WebGL2 视觉回归（主代理逐张目视审图通过）**：
  - `.venv/bin/python Tests/visual_regression_harness.py --out-dir .../scratch/qa_066 --sheets A,B,C,D --static-pose-rms` → `console_errors=[]`、`failed_requests=[]`、4 组裙装 `maxPenM=0.0`、`instanceCount=1`、静置休眠 `avgStepMs=0.0–0.3 ms`。
  - 已逐张审阅 `sheet_puff_and_tops.jpg`、`sheet_skirts_and_cloak.jpg`、`sheet_sit_wind_tunnel.jpg`、`sheet_sit_wind_tunnel_static.jpg`、`sheet_morph_states.jpg`：双角色过膝袜、蕾丝袜口、内裤及脚踝堆叠裙在站/走/挥手/转圈/坐姿/掀裙/半褪/褪至脚踝下均紧致贴腿、零发胖、零穿模。

### 2. 交付痕迹
- 已由 `merger` 校验 SHA-256 合入全部 7 个文件（`parts/part_spec.py`、`parts/build_parts.py`、`garments/state_engine.py`、`garments/export_live_assets.py`、`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`Tests/test_garment_fit_and_tapered_capsule_066.py`），双角色 `legwear_overknee_socks.glb` 与 `live_parts_index.json` 已就地更新；待公主在 `http://127.0.0.1:18090/` 实机确认后结单。
