---
id: zoetrope_multi_action_watercolor_bake_012
title: Stage 4B：升级走马灯多动作灯筒烘焙、分层纸娃娃与水彩锁墨着色器
status: completed
priority: high
tags:
- roadmap
- stage-4b
- webgl2
- watercolor
- uv-reel
session: conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf
---

# Stage 4B：升级走马灯多动作灯筒烘焙、分层纸娃娃与水彩锁墨着色器

## 任务目标与背景
路线图 Stage 4B（Zoetrope 2D 走马灯烘焙与水彩手绘质感升级出口）：将 3D 资产工厂的成果按需离线烘焙为超轻量纯 2D 走马灯贴图（供纯 2D 网页/小组件/2D 游戏场景与实时涂鸦工坊使用）。

### 核心目标与交付
1. **WebGL2 水彩手绘着色升级（立即去 3D 塑料味）**：将 `web/shaders.js` 中的平滑 3D 漫反射升级为**水彩阶梯晕染（Watercolor Cel-Ramp）**，并利用 `reel_aux` 的 `Part_ID` 与法线/深度跳变叠加粗细自然的手绘**锁墨外描边**。
2. **多动作灯筒批量烘焙与动作切换器**：扩展 `baker/` 接入真实 `Armature` 与 Stage 4A 动作片段，首批烘出 `走路 Walk`、`挥手 Wave`、`转圈 Twirl`、`托腮 Chin-Rest` 多条循环灯筒，在 WebGL2 播放器加入 0ms 动作切换器（同一张涂鸦画纸即时演活全部动作）。
3. **多部件分层纸娃娃深度合成**：支持将素体、发型、上衣、下装/裤裙分别烘成独立图层灯筒，按 `reel_aux` 深度/部件序实时叠层合成，实现纯 2D 层的自由换发型与上下装混搭。

备注：其中「水彩阶梯晕染 + 锁墨外描边」与「首批多动作切换」可直接在现有 Phase 1 MVP 之上优先落地，无需等待 Stage 3 全部完工。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`；参考规范：`kb/zoetrope_uv_reel_architecture_and_mvp.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Stage 4B · #012 交付验收）
- **质量与功能验证**：
  - Blender Metal GPU 烘焙：`.venv/bin/python baker/bake_action_reels.py --actions walk_casual wave_hello twirl_spin chin_rest --layered` 退出码 `0`（耗时 `3m28s`），烘出 4 条单 Pass 动作灯筒（`xiaoan_walk_casual`、`xiaoan_wave_hello`、`xiaoan_twirl_spin`、`xiaoan_chin_rest`）、1 条 3 层深度纸娃娃灯筒（`xiaoan_paperdoll_walk`：`body_base`、`hair_bob`、`dress_outfit`）、8 张配套画纸与 `assets/reels/reels_index.json`。
  - 合并后烘焙与编码单测：`node --check` + `.venv/bin/python -m unittest Tests/test_uv_baker.py Tests/test_multi_action_baker.py -v` -> **15/15 passed (20.872s)**。
  - 合并后 WebGL2 播放器单测：`.venv/bin/python -m unittest Tests/test_web_player.py -v` -> **5/5 passed (0.526s)**。
- **交付产物**：`baker/uv_encoding.py`（16-bit 深度编码 + `CANONICAL_HM08_PART_IDS`）、`baker/bake_action_reels.py`、`web/{shaders,player}.js`（三阶水彩 Cel-Ramp、3×3 锁墨描边、0ms 动作切换、FBO 深度纸娃娃合成器）、`web/{index.html,styles.css}`、`assets/reels/`、`assets/sheets/`、`Tests/test_multi_action_baker.py`。

- **修复日志（2026-12-11）**：修复 [player.js](file:///Users/kael/Projects/zoetrope/web/player.js#L122-L137) `normalizeReelEntry` 对 `reels_index.json` 中已含 `/reel.json` 的 `path` 字段重复拼接 `/reel.json` 导致 404 的问题；`node --check` 与 `.venv/bin/python -m unittest Tests/test_web_player.py -v` **5/5 passed (0.523s)**。

- **重烘与画纸修复日志（2026-12-11）**：修复 [bake_action_reels.py](file:///Users/kael/Projects/zoetrope/baker/bake_action_reels.py) 面部半透明穿洞/错位眼框、头发硬边高光条带与肩带浮高（`BVHTree.FromObject` 贴合至皮肤 `+4mm` / 泡泡袖 `+8mm`），并完成 Metal GPU 全量重烘（耗时 `3m35s`，退出码 `0`）。

- **状态回调说明（2026-12-11）**：管线与着色器机制已打通，但当前灯筒仅基于临时程序化简模烘焙；按用户要求回调至 `in_review`，待接入 `#009` 正式 3D 部件与 `#010` 正式赛璐璐画纸统一重烘（并提升单格分辨率）后完成最终视觉验收。

## 正式资产 640×640 重烘与 #016 分层升级（2026-12-11）
- **正式资产接入**：[bake_action_reels.py](file:///Users/kael/Projects/zoetrope/baker/bake_action_reels.py) 接入 `#009` 正式 3D 部件（`parts/assemble.py`：`hair_short_bob_flick`、`headwear_fox_ears`、`tail_fox_fluffy`、`top_puff_sleeve`、`bottom_skirt_a_line`）与 `#010` 正式小安赛璐璐立绘（`track1_xiaoan_sheet_albedo.webp` 经 Cycles `UVMap_Turnaround` 转烘至 `hm08 UVMap`、各部件 `UVMap` 与 `UVMap_Composite`，并清理躯干内衣保持纯净素体），叠加 `FaceNormalTransfer` + 平滑法线与 `abs(z_cam)` Reverse-Z 深度编码。
- **单格分辨率 & #016 独立分层**：升级至 **`640×640`（`2560×2560` 4×4 无损图集）**；`xiaoan_paperdoll_walk` 输出 6 个 `#016` 兼容独立图层（`body_base z=0`、`bottom z=18`、`top z=22`、`hair z=40`、`tail z=45`、`ear_acc z=48`）。
- **前端高光防过曝**：[shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js) 为 `SKIN`（`matId==16`）收紧高光上限（`<=1.02`）防止脸部五官冲白；[player.js](file:///Users/kael/Projects/zoetrope/web/player.js) 补齐 6 层中文标签并隔离 `#013` 战损开关。
- **合并后实测**：
  - Metal GPU 烘焙：`.venv/bin/python baker/bake_action_reels.py --actions walk_casual wave_hello twirl_spin chin_rest --layered` 退出码 `0`（耗时 `9m15s`）。
  - 烘焙与契约单测：`node --check` + `.venv/bin/python -m unittest Tests/test_uv_baker.py Tests/test_multi_action_baker.py Tests/test_three_layer_damage.py -v` -> **26/26 passed (37.789s)**。
  - 播放器单测：`.venv/bin/python -m unittest Tests/test_web_player.py -v` -> **5/5 passed (0.519s)**。
