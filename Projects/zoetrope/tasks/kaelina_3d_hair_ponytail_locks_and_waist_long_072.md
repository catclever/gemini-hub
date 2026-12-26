---
id: kaelina_3d_hair_ponytail_locks_and_waist_long_072
title: Kaelina 3D 头发补全（长马尾/长鬓角/及腰长发 · Hunyuan3D 方案 3A）
status: completed
priority: high
tags:
- kaelina
- hunyuan3d
- hair
- colab
session: conversation://d2ae1ce0-8de5-42cf-8a93-5759200ab8e0
---

# Kaelina 3D 头发补全（长马尾/长鬓角/及腰长发 · Hunyuan3D 方案 3A）

## 任务目标与背景
为 Kaelina 默认 `3d_anime`（3D 精模头）补全与原画一致的 3D 头发资产并打通双发型切换（方案 3A）：
- 保留现有高清 `anime_head_3d.glb` 脸部与颈圈焊接、以及 `#071` `eye_scale: 1.1` 动态表情不变；
- 使用 `kaelina` Pro+ Colab Tesla T4（纯 Python Google Drive REST v3）通过 `hunyuan3d-dit-v2-mv` + `hunyuan3d-paint-v2-0` 生成 3 个高分辨率纯头发 3D 部件：
  1. 长高马尾尾束（`kaelina_ponytail_tail`，垂至肩胛/文胸带高度 `Y ≈ 1.17m`）
  2. 长鬓角发束（`kaelina_side_lock`，左右对称镜像至锁骨 `Y ≈ 1.38–1.40m`）
  3. 及腰长直发幕布（`kaelina_waist_long`，垂至腰线 `Y ≈ 1.04m`，带 `Head/Neck/Spine2/Spine1` 柔顺权重防穿背）
- 在 Live 2.0 `3d_anime` 模式下接线 `state_part_override` 与 `worn`（长高马尾）↔ `waist_long`（及腰长发）切换。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 交付物
- `garments/assemble_kaelina_hair_3d.py`：纯 Python（零 `bpy`、沙盒内 4s 完成）聚类降面、零收缩 Taubin 平滑、65% 柱状动漫法线球融合、背部防穿模推离、`Head/Neck/Spine2/Spine1` 柔顺蒙皮与色阶对齐贴图封装。
- `assets/live_parts/kaelina_curvy/kaelina_ponytail_ext_3d.{glb,_sheet.png,_surf.png,_ao.png}`（`21,896` 顶点 / `47,243` 面，`Y=[1.175, 1.725]`）
- `assets/live_parts/kaelina_curvy/kaelina_waist_long_ext_3d.{glb,_sheet.png,_surf.png,_ao.png}`（`24,965` 顶点 / `60,012` 面，`Y=[1.037, 1.748]`）
- `web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/wardrobe_controller.js`：接线 `hair_extensions`、`state_part_override` 与 `3D 精模头` 下双发型按钮解锁；保留 `anime_head_3d.glb` 与 `#071` `eye_scale: 1.1` 不变。
- Colab 云端产物已存至 `gdrive_kaelina:zoetrope/hair_072/`（共消耗 `0.61 CU`，`kaelina` 已停机归零至 `0.00/hr`、`0` active）。

## 验证结论
- **质量验证**：
  - `node --check web/live_gbuffer.js web/live_stage_controller.js web/wardrobe_controller.js` → OK。
  - `.venv/bin/python -m unittest Tests/test_hybrid_2d_head_web.py Tests/test_anime_head_3d.py Tests/test_anime_head_3d_web_033.py Tests/test_kaelina_head_and_cel_parity_026.py -v` → **25/25 OK (48.495s)**。
  - Chrome 实测（`http://127.0.0.1:18090/?cb=smooth2`）：0 控制台报错、0 4xx/5xx；`及腰长发` 按钮已解锁并实时热加载，`女王高马尾`（正/背）与 `及腰长发`（背 3/4，58 FPS）长度、留白与平滑度显著提升（仅腰尾中下部仍有极轻微细波纹，远/中景自然）。
- **交付状态**：本地工作区修改完成，未执行 `git commit/push`。

## 补充修复（背面反光异常）
- **根因**：此前 `compute_smooth_normals` 中的柱状法线混合给 Y 分量加入了过大的固定正偏置（`+0.08`），使背面法线均值被抬高到 `ny ≈ +0.63`、持续触发 `computeHairSpecularHalo` 天使光环带，并导致 `37.8%` 三角面法线与真实几何法线反向。
- **修复**：在 `garments/assemble_kaelina_hair_3d.py` 中改为真实几何外法线 + 保折痕拉普拉斯法线平滑（仅混合 `dot > 0.25` 的邻接法线）并重建两套 GLB。
- **复验**：
  - 法线分布：`kaelina_waist_long_ext_3d.glb` `ny_p50=-0.015` / `dot_p50=0.961` / `frac<0=0.0718`；`kaelina_ponytail_ext_3d.glb` `ny_p50=-0.012` / `dot_p50=0.986` / `frac<0=0.0399`。
  - Chrome 实测（`http://127.0.0.1:18090/?cb=normals3`）：`及腰长发`（`Yaw 181° / 208°`）与 `女王高马尾`（`Yaw 181°`）背面异常锯齿反光斑完全消除，高光仅柔和落于发冠，0 控制台/网络报错。

## 二次根治（消除“泥浆感”——移除破坏性体素聚类降面）
- **根因**：`cluster_decimate()` 将薄发片正反两面顶点合并到了同一体素格内，产生非流形 `174.8°` 反转三角面（`norm_ang_p90 = 174.8°`），相邻面一明一暗加边缘泛白形成“泥浆感”。
- **修复**：`web/gltf_loader.js` 与 `web/live_gbuffer.js` 原生支持 `UNSIGNED_INT (5125)` 索引；移除 `cluster_decimate()`，直接导出 100% 原始流形 Hunyuan3D 网格（仅 2–3 轮轻度 Taubin 平滑）。
- **复验**：
  - `kaelina_waist_long_ext_3d.glb`（`138,294` 顶点，`uint32`）：`norm_ang_p50/p90 = [1.0°, 9.5°]`、`face_dot_p50 = 0.9998`、`frac<0 = 0.00173`。
  - `kaelina_ponytail_ext_3d.glb`（`93,802` 顶点，`uint32`）：`norm_ang_p50/p90 = [1.9°, 14.0°]`、`face_dot_p50 = 0.9995`、`frac<0 = 0.00033`。
  - Chrome 实测（`http://127.0.0.1:18090/?cb=manifold4`）：泥浆感完全消失、发丝柔顺飘逸、`116–120 FPS`、0 控制台/网络报错。
