---
id: head_to_body_skin_tone_alignment_097
title: 跨角色头身肤色自动对齐机制（自动头色标定 + 冷暖色板派生 + Pass 1 色温亮度补偿）
status: completed
priority: high
tags:
- skin-tone
- color-alignment
- shaders
- hd-sheets
session: conversation://1f0d46e6-cdab-48a1-b28f-78a09b3b87b8
---

## 目标
构建跨角色、可复用的「头身肤色自动对齐机制（Head-to-Body Skin-Tone Alignment）」，彻底消除 `kaelina`（冷白瓷肤色）等角色头部与躯干之间的色温/亮度落差，同时保持 `xiaoan`（暖蜜桃肤色）现有视觉效果零回退。

## 核心架构
1. **后端自动头色标定与冷暖和谐色板派生（`garments/skin_tone_align.py` + `garments/hd_sheets.py` + `garments/character_profiles.py`）**：
   - 自动从角色 3D 头部真实纹理（`anime_head_face_base.png` / `anime_head_sheet.png` 脸颊与下颌皮肤 ROI，回退至 `character_profiles.py` / `live_parts_index.json` `skin_base_rgb`）测量基准头色 `head_skin_rgb`，并根据色度冷暖指标计算连续冷暖系数 `coolness ∈ [0.0, 1.0]`（小安 `~0.05` 保持原暖蜜桃；公主 `~0.85` 识别为冷白瓷）；
   - `derive_harmonized_skin_palette(head_skin_rgb, coolness)` 自动派生全套和谐 BJD 皮肤精绘色板（`skin_base` 1:1 锁定头色，冷白角色自动将阴影/折痕/乳晕/关节红晕由暖橘棕转向清透冷白瓷粉玫瑰色系，零灰脏、零偏黄）；
   - 纯 Python 同步将 `skin_tone_alignment`（`head_skin_rgb`、`coolness`、`body_lift`、`shadow_cool_shift`）写入 `assets/live_parts/live_parts_index.json`（无需 `bpy`）。
2. **前端实时 WebGL2 头身色温与亮度对齐（`web/shaders.js` + `web/live_stage_controller.js` + `web/player.js` / 对应透传模块）**：
   - Pass 1 新增 `uniform vec4 u_skinToneAlign`（`coolness, bodyLift, shadowCoolShift, enabled`，0 新增采样器严守 `<= 8`，0 新增顶点属性，严守零皮肤 Sobel 与 `partId==1` 头部洁净）；
   - 根据 `coolness` 将 `u_realisticSkinVolume` 躯干/四肢的 `warmSkinShadow`、`cavityAoTint`、`sssWarmGlow`、`skinSpecCol`、`rimSheenCol` 平滑插值至冷白粉玫瑰色阶，并用 `bodyLift` 补偿 3D 平面赛璐璐头模与立体躯干的亮度差（使公主胸颈实测 RGB 与其冷白脸部 `[248, 233, 218]` 高度对齐，而小安维持原有暖蜜桃质感）；
   - 暴露 `window.ZoetropeSkinToneAlign` 实时调试/A-B 开关接口（支持任意未来角色自动读取 `live_parts_index.json` 或自动从 `u_head2dSkinBaseRgb` 推算）。

## 验证计划
- 后端纯 Python 单测验证双角色头色提取、冷暖系数分化、小安色板保真与公主冷白粉玫瑰派生、以及 `live_parts_index.json` 同步安全无损；
- 前端单测验证 `u_skinToneAlign` 透传、GLSL 全符号审计、`<= 8` 采样器红线、小安近零偏置与公主冷白偏移；
- 实机 Chrome WebGL2 截图定量核验：公主脸部 vs 胸/颈 RGB 差值显著收敛至冷白一致，且小安保持原暖蜜桃观感。

## 验证结论（双轨验收 · 待用户实机确认）
1. **质量验证（单测 + 实机定量 RGB 核验）**：
   - 后端单测：`Tests/test_head_to_body_skin_tone_alignment_097.py` + `Tests/test_body_full_anatomy_hd_sheets_088.py` → **8/8 PASSED**（含二次去重校准后的 `skin_tone_align.py` 验证）。
   - 前端单测：`node --check`（`shaders.js`, `gl_utils.js`, `reel_engine.js`, `live_stage_controller.js`）+ `Tests/test_live_skin_tone_alignment_097.py` + `Tests/test_live_body_refinement_and_jiggle_089.py` → **10/10 PASSED**（0 新增采样器、Pass 1 严格 `<= 8`、GLSL 全符号审计 0 报错）。
   - Chrome WebGL2 实机定量验收（`http://127.0.0.1:18090/?nocache=6`，0 console error / 0 HTTP 404）：
     - **公主 Kaelina**：从原先脸 `[248, 233, 218]` vs 胸 `[241, 217, 201]`（偏黄偏暗 `-16G/-17B`）精准收敛至脸 `[248, 233, 218]` vs 颈 `[249, 234, 220]` / 上胸 `[246, 229, 220]` / 腹部 `[249, 234, 225]`，消除二次叠加过曝且完整保留冷白瓷樱花粉玫瑰立体精雕层次；
     - **小安 Xiaoan**：自动识别 `coolness = 0.00` / `body_lift = 0.00`，保持暖蜜桃肤色零漂移。
2. **交付轨迹**：
   - 新增 [skin_tone_align.py](file:///Users/kael/Projects/zoetrope/garments/skin_tone_align.py)，合并更新 [hd_sheets.py](file:///Users/kael/Projects/zoetrope/garments/hd_sheets.py)、[character_profiles.py](file:///Users/kael/Projects/zoetrope/garments/character_profiles.py)、[shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js)、[gl_utils.js](file:///Users/kael/Projects/zoetrope/web/gl_utils.js)、[reel_engine.js](file:///Users/kael/Projects/zoetrope/web/reel_engine.js)、[live_stage_controller.js](file:///Users/kael/Projects/zoetrope/web/live_stage_controller.js)，刷新双角色 `assets/sheets_hd/` 并同步 `skin_tone_alignment` 至 `assets/live_parts/live_parts_index.json`。
