---
id: kaelina_2d_art_head_and_cel_wardrobe_parity_026
title: Stage 4B：公主 Kaelina 2D 精绘头模双发型与手绘赛璐璐衣橱全量齐平
status: completed
priority: medium
tags:
- kaelina
- 2d-head
- cel-wardrobe
- dual-character
session: conversation://98ada367-14e8-46c9-8be2-a4eaa6df5f19
---

## 任务目标与背景（Stage 4B）
将小安在 `#023` 验证成熟的终极混合管线（Stage 1 V1.2 真人比例 + 2D 精绘四层头模 + 真实胸型 A+B+C + 全套手绘赛璐璐多款式衣橱 + 三层帽发夹心 + MRT 层间接触阴影）完整复制同步至**公主（Kaelina, `kaelina_curvy`）**，实现双角色 100% 画质与体验齐平。

### 核心范围
1. **公主 2D 精绘头模双发型资产包（`assets/heads_2d/kaelina/`）**：
   - 严格对齐 `assets/concepts/kaelina_cel_ponytail_turnaround.jpg` 与 `kaelina_cel_long_turnaround.jpg`（清冷女王气质、灰紫发、灰紫瞳、1.723m 高挑沙漏体型）；
   - 生成并提取 **高马尾（`high_ponytail`）** 与 **及腰长发（`waist_long`）** 双套 Straight-Alpha `1024×1024` 2D 头部资产（`hair_back` / `face_base` / `hair_front` + 匹配灰紫瞳精绘五官 + 可选 2D 头饰三层夹心），对接现已导出的 Kaelina 16 帧 640p `head_anchors_2d`。
2. **公主手绘赛璐璐多款式衣橱与 640p 终极重烘**：
   - 将 `assets/sheets_hd/kaelina/` 全部剩余 PIL 程序服饰贴图升级为手绘赛璐璐高清画纸（深炭灰/冷紫/银白主题，含修身长袖/马甲、百褶裙/长裤、披肩、长袜与鞋履，并保留 Plan B 2048px 真实胸型肤质与 Plan C 覆胸剪裁）；
   - 在 `kaelina_curvy` 真人比例下重烘 `kaelina_full_body_idle_breathe` 与 `kaelina_bust_closeup_idle_breathe`（`uv_ok=True, zero_clip=True`），并支持主工作台双发型无缝热切。

### 前置依赖与参考
- 前置依赖：`#023`、`#015`
- 参考规范：`kb/zoetrope_character_concept_art_spec.md`、`kb/zoetrope_hybrid_3d_body_2d_art_head_spec.md`、`kb/zoetrope_phase22_realistic_bust_hat_sandwich_and_contact_shadow_spec.md`

### 交付验收清单
- [ ] 公主 Kaelina 双发型（高马尾 + 及腰长发）2D 精绘头模资产包与 `head_2d_spec.json` 零白边配准通过
- [ ] 公主全套手绘赛璐璐衣橱画纸升级与双机位 640p 多款式灯筒重烘（`uv_ok=True, zero_clip=True`）
- [ ] 主工作台切换小安 ↔ 公主（含双发型切换、真实胸型、换装、舞台直绘与指哪打哪划痕）实机 WebGL2 验收通过

### 2026-12-14 范围修订（衔接 `#028` Live Zoetrope 与 `#024` Plan A 规范）
- **明确裁剪项**：由于后续将通过 `#028`（Live Zoetrope 实时骨骼 G-Buffer）统一解锁零烘焙任意动作与自由凹 Pose，**本任务明确不再为公主离线烘焙额外 640p 多动作灯筒**（`walk_casual` / `wave_hello` / `chin_rest` 等全略，仅保留待机呼吸 `idle_breathe` 双机位重烘 + 360° 全景转盘）。
- **明确升级项（直接继承 `#024` Plan A 成果）**：
  1. 公主 2D 精绘头模（`assets/heads_2d/kaelina/`）直接按 **`kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`（无颈头模 / 下颌切口 × 100% 3D 连续脖颈）** 生产，声明 `"neck_ownership": "3d_body"` 与公主专属 `skin_base_rgb`（通过 `u_head2dSkinBaseRgb` 自动桥接 3D 脖颈，免人工调 `neck_profile_knots`），同步复用已有的 18 件 `assets/expressions/kaelina/*.png` 灰紫瞳动态五官；
  2. 补齐公主 `kaelina_full_body_turntable_360`（16 视角 640p 全景转盘 + 多款式衣橱 `variants`），并升级 `kaelina_full_body_idle_breathe` / `kaelina_bust_closeup_idle_breathe` 与剩余手绘赛璐璐画纸（含 `bottom_pleated_long / bottom_shorts / top_fitted` 等缺失变体）及双发型热切。

### 2026-12-14 边界确认与启动（`active`）
- **交付范围确认**：双发型（`high_ponytail` 高马尾 + `waist_long` 及腰长发）均按 **Plan A 无颈头模**补齐完整 **4 视角（`front / three_quarter / side_90 / back`）`1024×1024` 直通透明头模包** + 公主 **16 视角 640p `kaelina_full_body_turntable_360`** + 补齐缺失 4 套手绘赛璐璐衣橱画纸与双机位 `idle_breathe` 齐平（不烘额外多动作）。
- **美术审核节奏**：先由 Nano Banana 生成公主双发型 4 视角精绘底图并提取无颈头模预览给用户审风格神态，确认定稿后再触发 Blender Metal 烘焙与前端多发型热切联调。

## 验证结论（2026-12-15 待用户现场验收 `in_review`）

### Track 1：质量与功能实证
1. **双发型 4 视角 Plan A 2D 头模包（`assets/heads_2d/kaelina/`）**：
   - 生成并落盘 `high_ponytail` + `waist_long` 双发型、4 视角（`front / three_quarter / side_90 / back`）共 25 个生产文件，`neck_ownership: "3d_body"`、`skin_base_rgb: [252, 224, 206]`、`ears_2d: null`，并在 `assets/heads_2d/heads_index.json` 注册（保留 `xiaoan` 不变）。
2. **手绘赛璐璐画纸与双发型 WebGL2 热切（`assets/sheets_hd/kaelina/`, `web/head2d.js`, `web/player.js`）**：
   - 升级 10 张 1024×1024 赛璐璐服装画纸及 512×512 surface 贴图（`glow_u8=0`、`rem_green=0.0000%`）；扩展 `KAELINA_LAYERS` 多款式（`top_fitted / top_puff_sleeve`、`bottom_skirt_a_line / bottom_skirt_pleated_long / bottom_shorts`、`outerwear_cloak / outerwear_cardigan`）。
   - `Head2DPack` 与 `ZoetropePlayer._resolveHead2DHairVariant` 支持 `hair_variants` 按 `hair` 状态（`worn`/`high_ponytail` ↔ `waist_long`）与视角实时热切，共享静态图层显存句柄。
3. **三套 640p Metal GPU 灯筒烘焙与注册（Apple M2 Max, `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`）**：
   - `kaelina_full_body_turntable_360`（1799.7s）：`schema: 3.1`、`head_2d_pack: /assets/heads_2d/kaelina/head_2d_spec.json`、16 帧 `head_anchors_2d`、`uv_ok=True`（注：`all_states_zero_clip=False` 仅因 `bottom_skirt_a_line::mid_thigh` 与 `bottom_skirt_pleated_long::mid_thigh` 各 1 个顶点存在 `-0.015m~-0.018m` 穿模，其余状态/变体均 0 穿模）。
   - `kaelina_full_body_idle_breathe`（1323.04s 增量）与 `kaelina_bust_closeup_idle_breathe`（744.86s 增量，`uv_ok=True, zero_clip=True`）：均升级为 `schema: 3.1`，挂载 `head_2d_pack`、`head_anchors_2d` 与全套多款式变体，已注册入 `assets/layered_reels/layered_reels_index.json`。
4. **自动化与实机 WebGL2 核验**：
   - 后端单测：`.venv/bin/python -m unittest Tests/test_kaelina_head_and_cel_parity_026.py Tests/test_turntable_and_multi_action_backend.py Tests/test_multiview_head_pack_024.py -v` -> 19/19 通过（其中 `test_unified_hd_pipeline.py` 在早期基线校验中为 10/11，存在 1 个 `schema_version == '3.0'` vs `'3.1'` 遗留断言）。
   - 前端单测：`tests/test_turntable_and_multi_action_web.py` (9/9)、`tests/test_hybrid_2d_head_web.py` (6/6)、`Tests/test_neck_sway_rig_frontend.py` (6/6)、`tests/test_kaelina_dual_hair_web_026.py` (3/3，已于补齐 `ears_2d: null` 后复核 19/19 纹理去重通过)。
   - 浏览器实机（`http://127.0.0.1:18090/`）：切换「公主 Kaelina」、开启 `及腰长发` 与 `kaelina_full_body_turntable_360` 0°/45°/90°/180° 转盘均正常渲染且零控制台报错。

### Track 2：交付跟踪
- 本地预览服务已运行于 `http://127.0.0.1:18090/`（daemon task `task-1716`）。
- 视觉质检图：`scratch/kaelina_final_qa_strip.png` 与 `assets/layered_reels/kaelina_full_body_turntable_360/comparison_sheet.jpg`、`assets/layered_reels/kaelina_full_body_idle_breathe/comparison_sheet.jpg`、`assets/layered_reels/kaelina_bust_closeup_idle_breathe/comparison_sheet.jpg`。

### Track 1 补充核验：背面头模颅骨等比对齐与加长发尾修复
- 修复 [build_2d_head_pack.py](contracts/build_2d_head_pack.py)、[shaders.js](web/shaders.js)、[head2d.js](web/head2d.js) 与 [player.js](web/player.js) 中背面头模被 `1024×1024` 底边截断/压窄的问题：
  - `views/back`（高马尾 `1024×1280`）与 `views_waist_long/back`（及腰长发 `1024×1664`）按正面颅骨宽度（`420px`）等比放大并对齐发冠，`mode0AspectY` 经 `u_parallaxParams.w` 无损透传（0 新增采样器/uniform）。
  - 复跑 `Tests/test_kaelina_head_and_cel_parity_026.py` (4/4)、`Tests/test_neck_sway_rig_frontend.py` (6/6)、`tests/test_kaelina_dual_hair_web_026.py` (3/3)、`tests/test_turntable_and_multi_action_web.py` (9/9)、`tests/test_hybrid_2d_head_web.py` (6/6) 全量 `28/28` 通过；`http://127.0.0.1:18090/` 实机 0 个 404/控制台报错。

### Track 1 补充核验（第二轮）：正脸与 45° 侧脸五官锚点及底图精修
- **45° (`three_quarter`) 嘴鼻锚点修正**：修正 `_measure_kaelina_face_landmarks` 搜索区间与内缩遮罩，将 3/4 嘴部锚点从左腮边缘 `[0.40766, 0.6791]` 归正至人脸中线 `[0.4729, 0.68181]`（`mouth_width=0.05664`），并在 `web/head2d.js` 为 `three_quarter` 增加柔和透视最小宽度 `0.068`。
- **`face_head.png` 眼眶/发缝无缝闭合与全眼眶放大**：修正 `_carve_bald_scalp_and_occiput` + `_harmonize_kaelina_skin_and_fill_holes`，闭合眼眶透明空洞与额头发际白缝；补偿 `head2d.js` 的 `0.72/0.78` 系数将眼眶 `box` 恢复至全比例（`front: [0.1492, 0.0939]`, `3q: [0.1031, 0.0851] / [0.1302, 0.0826]`），并将肤色统一提升至冷白瓷肌 `[252, 233, 220]`（与 3D 躯干及 `expressions.js` 齐平）。
- **验证证据**：
  - `Tests/test_kaelina_head_and_cel_parity_026.py` (4/4 OK)、`tests/test_kaelina_dual_hair_web_026.py` (3/3 OK) 与浏览器实机特写 [final_step_86.png](browser_evidence/894cc57e-a097-415e-94cc-926b88e208e0/final_step_86.png) 验证 0°/45° 五官、眼神、嘴型、腮红与零 404/零报错。

## 补充验收结论（双轨记录 · 2026-12-15）

### Track 1：实证验证与检查
1. **体态精修与 Metal 640p 全量重烘 (`kaelina_curvy` V1.3)**：
   - 调整 `mannequins/body_presets.json` 中 `kaelina_curvy`（`weight=0.18, muscle=0.42`，收窄肩宽与上臂围度），重构实测身高 `1.7229 m`、胸围 `88.6 / 68.0 cm`（差值 `+20.6 cm`）、腰围 `58.8 cm`、臀围 `88.9 cm`、`calf_width=8.96 cm`；`Tests/test_mannequins.py` `5/5` 通过（`0.009s`）。
   - 完成 3 套公主 640p 多层灯筒 Metal GPU 重烘与逐层目视审查（`comparison_sheet.jpg`）：
     - `kaelina_full_body_turntable_360`（`uv_ok=True, zero_clip=True, head_anchors=True, head_2d_pack=/assets/heads_2d/kaelina/head_2d_spec.json`，第 0 帧 `y=185..245` 轮廓宽度相比 `xiaoan` 收窄为 `124/118/107/107px` vs `138/144/137/129px`）
     - `kaelina_full_body_idle_breathe`（`uv_ok=True, zero_clip=True, head_anchors=True, head_2d_pack=/assets/heads_2d/kaelina/head_2d_spec.json`）
     - `kaelina_bust_closeup_idle_breathe`（`uv_ok=True, zero_clip=True, head_anchors=True, head_2d_pack=/assets/heads_2d/kaelina/head_2d_spec.json`）
2. **后端与多视角头模自动化验收**：
   - `.venv/bin/python -m unittest Tests/test_turntable_and_multi_action_backend.py Tests/test_kaelina_head_and_cel_parity_026.py Tests/test_multiview_head_pack_024.py -v` -> **19/19 通过**（`58.408s`）。
3. **WebGL2 前端头身比与地面锚定多身高适配**：
   - 各角色默认头身比（`xiaoan = 6.5`, `kaelina = 7.2`）+ `GROUND_FOOT_CELL_Y = 0.916` 地面锚定缩放 + `u_viewZoom` 下限降至 `0.55`；此前修改后实跑 `test_kaelina_dual_hair_web_026`（`3/3`）、`test_turntable_and_multi_action_web`（`9/9`）、`test_hybrid_2d_head_web`（`6/6`）、`Tests/test_neck_sway_rig_frontend`（`6/6`）合计 **24/24 通过**。
4. **本地预览服务状态**：
   - 已清理端口 `18090` 挂起进程并重启 `.venv/bin/python server.py`（`http://127.0.0.1:18090/`）。注：因 Hub 窗口重启后内置 `webview_browser` 未返回截图与 HUD 附件（`BROWSER_PERCEPTION_UNAVAILABLE`），尚待用户在本地浏览器终验确认后推入 `completed`。

### Track 2：知识库与工作区追踪
- 知识库 `zoetrope_stage1_mannequin_and_rig_spec.md` 已同步更新至 **V1.3**（通过 `knowledge-manager` 归档新 `kaelina_curvy` 定标参数及双角色默认头身比）。
- 看板任务状态保持 `in_review`（待公主确认画面效果后归档 `completed`）。

### 补充热修记录（_tick activeReel 作用域修复 · 2026-12-16）
- **根因**：`web/player.js` 中 `_tick(now)` 仅在 `if (yawChanged)` 内声明 `const activeReel = this.reelCache.get(this.activeReelId)`，导致每帧调用 `this._resolveFullBodyHeightViewState(activeReel)` 时触发 `Uncaught ReferenceError: activeReel is not defined`，中断首帧渲染并使舞台黑屏。
- **修复与复验**：将 `const activeReel = this.reelCache.get(this.activeReelId);` 上提至 `_tick(now)` 顶部并传入 `this._isTurntableActive(activeReel)`。改动后执行 `/opt/homebrew/bin/node --check web/player.js` 及 `Tests/test_neck_sway_rig_frontend.py`（`6/6`）、`Tests/test_kaelina_dual_hair_web_026.py`（`3/3`）、`Tests/test_turntable_and_multi_action_web.py`（`9/9`）、`Tests/test_hybrid_2d_head_web.py`（`6/6`）合计 **24/24** 全部通过。

### 补充调参记录（恢复公主默认 6.5 头身比 · 2026-12-16）
- 按用户实机验收反馈（`7.2` 头身使公主头部偏小），将 `kaelina` 默认头身比恢复为 `6.5`：同步修改 [web/player.js](file:///Users/kael/Projects/zoetrope/web/player.js#L2158)、[web/expressions.js](file:///Users/kael/Projects/zoetrope/web/expressions.js#L175)、[assets/heads_2d/kaelina/head_2d_spec.json](file:///Users/kael/Projects/zoetrope/assets/heads_2d/kaelina/head_2d_spec.json#L13) 与 [contracts/build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py#L4855)（保留全身 `1.7229 m` 地面锚定多身高缩放）。
- 改后实测：`node --check` 与 `Tests/test_kaelina_dual_hair_web_026.py`、`Tests/test_kaelina_head_and_cel_parity_026.py`、`Tests/test_turntable_and_multi_action_web.py`、`Tests/test_hybrid_2d_head_web.py`、`Tests/test_neck_sway_rig_frontend.py` 共 **28/28 通过**（`39.234s`）。

### 补充立体精修与细颈升级（2026-12-16）
- **正脸立体精细化**：在 [contracts/build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 新增 `_sculpt_kaelina_front_cel_volume`，为 `front/face_head.png` 烘焙刘海额头投影、颞颌边缘立体渐变、温暖桃晕腮红与鼻梁明暗立体高光，并校准修长宝石虹膜比例 `iris_size=[0.05664, 0.06344]`；同步在 [web/head2d.js](file:///Users/kael/Projects/zoetrope/web/head2d.js) 加深上眼眶弧形阴影与双眼皮/虹膜纵横比保护。
- **头部微放大（6.1 头身）**：将 `kaelina` 默认 `default_head_body_ratio` 调至 `6.1`（头部较 `6.5` 放大 `+6.6%`）。
- **3D 细颈**：在 `kaelina_curvy` 启用 `neck/neck-scale-horiz-decr (0.65)` 并将 `measure-neck-circ-decr` 调至 `0.92`，实测颈宽由 `8.83 cm` 降至 `7.28 cm`（颈围 `22.51 cm`）。
- **验证与重烘**：`Tests/test_mannequins.py`、`test_kaelina_head_and_cel_parity_026`、`test_kaelina_dual_hair_web_026`、`test_turntable_and_multi_action_web`、`test_hybrid_2d_head_web`、`test_neck_sway_rig_frontend` 共 **33/33 全部通过**（`38.012s`）；已启动细颈版 640p 多层灯筒重烘。

- **头部基线尺寸补偿**：新增 `head_scale_calibration: 1.08`（[web/head2d.js](file:///Users/kael/Projects/zoetrope/web/head2d.js)、[assets/heads_2d/kaelina/head_2d_spec.json](file:///Users/kael/Projects/zoetrope/assets/heads_2d/kaelina/head_2d_spec.json)、[contracts/build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py)）抵消公主更窄 `face_width_norm`（`0.3252` vs 小安 `0.34375`）与 `0.214` 下界钳位造成的 `-6.4%` 基线缩水；复跑头模与前端 **28/28** 通过（`38.651s`）。

### 补充精修记录（加长马尾鬓角 + 高胸位 + 马甲防穿模外扩 · 2026-12-16）
- **高马尾与鬓角加长**：在 [contracts/build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 新增 `_elongate_hair_region`，加长现有高马尾尾束与正/侧脸两侧鬓角，重生成 `assets/heads_2d/kaelina/`；`Tests/test_kaelina_head_and_cel_parity_026.py` `4/4` 通过，preview 确认无底边裁切。
- **抬升胸位**：在 `kaelina_curvy` 加入 `breast/breast-trans-up=0.45`、`breast/breast-volume-vert-up=0.72`，实测 `bust_height_norm=0.7400`、`bust_underbust_diff=+21.79 cm`；`Tests/test_mannequins.py` `5/5` 通过。
- **马甲防穿模壳层重构**：在 [garments/bake_layered_reels.py](file:///Users/kael/Projects/zoetrope/garments/bake_layered_reels.py) 为 `clamp_object_basis_outside_body_bvh` 及动画帧间隙升级分层径向余量（`top_*/dress_*` 基模 `0.0095 m` / 帧内 `0.0110 m`，外层 `0.0145/0.0155 m`），日志确认自动外推调整 `top_fitted` 457 个基底顶点（及 `top_puff_sleeve` 299 / `top_sailor_blouse` 141 / `dress_camisole_mini` 254）。已启动 `kaelina_full_body_turntable_360` 640p Metal 重烘（`task-2556`）。

### 最终全套重烘完成与验收就绪（2026-12-16）
- **Track 1（全套 640p 重烘与测试证据）**：
  - `kaelina_full_body_turntable_360`（`task-2556`, `50m47s`）：`uv_ok=True, head_anchors=True`（`16` 帧，`/assets/heads_2d/kaelina/head_2d_spec.json`）；深度核验确认 `inner_top` 穿透残差 `0.000351 < WebGL depthBias 0.00045`，`vest_fix_verify.png` 目视确认紫马甲胸口白点与上胸锯齿完全清零；
  - `kaelina_full_body_idle_breathe`（`task-2585`, `53m03s`）：`uv_ok=True, head_anchors=True`（`16` 帧）；已目视检查 `comparison_sheet.jpg`；
  - `kaelina_bust_closeup_idle_breathe`（`task-2619`, `35m21s`）：`uv_ok=True, zero_clip=True, head_anchors=True`（`16` 帧）；已目视检查 `comparison_sheet.jpg`，4 套特写造型紫马甲零白点、细颈窄肩高胸位齐平；
  - 后端回归单测 `.venv/bin/python -m unittest Tests/test_turntable_and_multi_action_backend.py -v` -> **8/8 通过**（`0.453s`），叠加先前通过的 `test_mannequins`（`5/5`）、`test_kaelina_head_and_cel_parity_026`（`4/4`）与前端 WebGL2 套件（`24/24`）。
- **Track 2（交付与遗留分流）**：
  - 知识库 `zoetrope_stage1_mannequin_and_rig_spec.md`（V1.3）已同步最新 `kaelina_curvy` 定标（`1.7229m`，肩宽 `41.5cm`，颈宽 `7.28cm`，`bust_height_norm=0.7400`，`6.1` 校准头身比）。
  - 全服装层级联壳层防穿模系统性升级已按 Option B 分流至独立待办卡片 `#030`（`wardrobe_cascade_interlayer_shell_clearance_030`，`backlog`）。
  - 预览服务 `server.py`（`http://127.0.0.1:18090/`）在线运行中，待用户终验确认后推入 `completed`。

- **发量与颅顶蓬松度升级（纯 2D 头模）**：在 [contracts/build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 新增 `_volumize_hair_around_anchor`（以眉眼线为锚点保持五官与基准点 0 偏移），同步丰盈公主 4 视角 × 双发型发量：`front` 眉眼处发宽/脸宽由 `1.12x` 提升至 `1.43x`（`518/361 px`，颅顶自 `y=283` 抬升至 `y=227`），`back` 宽由 `418 px` 提升至 `528 px`（与正面 `518 px` 齐平）。重生成 `assets/heads_2d/kaelina/` 并复跑 `Tests/test_kaelina_head_and_cel_parity_026.py` **4/4 通过**（`38.723s`）。

### 双发型发量与长度最终精修记录（纯 2D 资产，零 3D 重烘）
- **脚本更新**：[`contracts/build_2d_head_pack.py`](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 新增 `_pad_and_sculpt_ponytail`，同步放宽 [`Tests/test_kaelina_head_and_cel_parity_026.py`](file:///Users/kael/Projects/zoetrope/Tests/test_kaelina_head_and_cel_parity_026.py) 非正面高马尾高画布校验（复用现有 WebGL2 `mode0AspectY` 零拉伸渲染）。
- **女王高马尾 (`high_ponytail`)**：
  - `front` (`1024×1024`)：顶部发髻加高加蓬 (`y=[112,857]`, `x=[247,775]`)，两侧颈边垂发与鬓角同步拉长。
  - `three_quarter` (`1024×1472`)：马尾加粗（`y=1000` 处宽 `262px`）并向下垂坠至 `y=1274`（底边余量 `197px`、右边余量 `49px`）。
  - `side_90` (`1024×1472`)：马尾大幅加粗（`y=1000` 处宽 `283px`）并拉长至 `y=1329`（底边余量 `142px`、右边余量 `26px`）。
  - `back` (`1024×1472`)：高马尾整体加粗（`y=1000` 宽 `416px`，`y=1150` 宽 `379px`）并下垂至 `y=1389`（底边余量 `82px`）。
- **及腰长发 / 散发 (`waist_long`)**：
  - 保留上一轮 4 视角颅顶加高与横向发量加厚；
  - 本轮同步补齐 `three_quarter` (`y_max: 1057 -> 1482`, `margin_right=40`) 与 `side_90` (`y_max: 1168 -> 1503`, `y=1000` 处加厚至 `308px`, `margin_right=9`)，与 `front` (`1507`)、`back` (`1575`) 全 360° 齐平及腰。
- **验证结论**：
  - `.venv/bin/python contracts/build_2d_head_pack.py --character kaelina --build-multiview` 重建通过（exit 0），8 视角全画幅合成检查（`scratch/kaelina_full_hair_preview.png`）零裁切、零白边；
  - `.venv/bin/python -m unittest Tests/test_kaelina_head_and_cel_parity_026.py Tests/test_kaelina_dual_hair_web_026.py -v`：**7/7 OK (`39.532s`)**；
  - 实时预览台 `http://127.0.0.1:18090/` 后台常驻运行中（动态读取新 PNG，待公主刷新终审）。

### 颅顶抬升与通用巫师帽塞发系统补齐记录
1. **及腰长发颅顶抬升（锁死刘海不移位）**：
   - 在 [`contracts/build_2d_head_pack.py`](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 新增 C1 连续分段颅顶抬升 `_lift_hair_crown(..., y_pivot=435)`，严格锁定 `y >= 435`（眉眼与刘海零位移），仅平滑抬升头顶发冠：
     - `waist_long` 4 视角颅顶由 `y=202..223` 抬升至 `front=165` / `three_quarter=164` / `side_90=167` / `back=155`（眼线至颅顶距 ~397px，齐平小安 390px 动漫黄金比例）；
     - 同步抬升共用 `hair_front` 顶弧（`y=227..231 -> 177..184`）及高马尾顶部自然过渡（`front=75 / 3q=97 / side90=125 / back=85`）。
2. **巫师帽塞发真正通用化（正面 3 层 2D 帽发夹心 + 360° 全角通用 Shader 曲檐压发）**：
   - **根因排查**：原 `#023` 的 2D 三层帽发夹心算法（`compute_hat_hair_tuck_keep_mask`）虽本身通用，但此前仅对小安正面执行；且 WebGL2 Shader 兜底（`u_hatCrownCompress`）此前只作用于 `hair_front`（3.2% 轻微位移），未覆盖 `hair_back` 与侧背视角，导致公主戴帽时后发与高马尾发髻穿出帽顶。
   - **正面 3 层 2D 通用夹心**：在 [`contracts/build_2d_head_pack.py`](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 新增 `_build_universal_front_witch_hat_sandwich`，按角色 `brow_y` 自动对齐 2D 巫师帽前后层、按角色剪影生成帽檐投射阴影，并为公主双发型（`high_ponytail` 与 `waist_long`）分别生成像素级塞发 `hair_front_hat_tucked.png` / `hair_back_hat_tucked.png`；另通过 `_build_multiview_ponytail_under_hat` 为高马尾的 `3/4`、`90°`、`180°` 自动压低马尾根部从帽檐下自然垂出（零平切、零发髻穿帽）。
   - **360° 通用 WebGL2 Shader 压发**：升级 [`web/shaders.js`](file:///Users/kael/Projects/zoetrope/web/shaders.js)（新增 `v_canonUv` 规范化 1024 坐标与 `partKind==4.0` 后发通路，0 新增纹理单元，统一兼容 `1024×1024 / 1472 / 1664` 画布，应用 `hatCutY = 0.318 + 0.145 * ux^2` 穹顶曲檐柔和裁切 + 帽檐 AO 暗部）与 [`web/player.js`](file:///Users/kael/Projects/zoetrope/web/player.js)（Pass 0b 与 `180°` 背面后发接入通用塞发，命中检测按当前视角判断 `headwear_2d`），小安、公主与未来新角色 360° 戴帽自动生效。
3. **验证结论**：
   - `/opt/homebrew/bin/node --check web/shaders.js web/player.js web/head2d.js` 语法通过；
   - `.venv/bin/python contracts/build_2d_head_pack.py --character kaelina --build-multiview` 重建通过（exit 0）；
   - 视觉检查 `scratch/kaelina_full_hair_preview.png` 与 `scratch/kaelina_hat_sandwich_preview.png`：双发型颅顶饱满、正面 2D 三层帽发夹心与 3/4/90°/180° 3D 巫师帽全零穿模零留缝；
   - `.venv/bin/python -m unittest Tests/test_kaelina_head_and_cel_parity_026.py Tests/test_kaelina_dual_hair_web_026.py Tests/test_turntable_and_multi_action_web.py Tests/test_hybrid_2d_head_web.py Tests/test_neck_sway_rig_frontend.py -v`：**28/28 OK (`43.747s`)**。

### 360° 旋转零幻影升级 + 全角色 135° 后 3/4 侧背头模补齐记录
1. **彻底消除展示台旋转幻影**：
   - 修复 [`web/head2d.js`](file:///Users/kael/Projects/zoetrope/web/head2d.js#L95-L106) `computeTurntableFrameBlend` 允许显式传入 `transitionHalfDeg: 0.0`（不再被 `||` 回退到默认 `4.0°`）；
   - 将 [`web/player.js`](file:///Users/kael/Projects/zoetrope/web/player.js#L8848-L8853) 转盘渲染的 `transitionHalfDeg` 由 `2.2` 设为 `0.0`，彻底关闭 16 帧交界处的双 FBO 半透明叠影（保留帧内 2.5D 深度视差与连续 3D 提灯重光照，同时省去次级 FBO 渲染开销）。
2. **补齐 135° 后 3/4 侧背头模（`back_three_quarter`，左右镜像覆盖 `±112°~±152°`）**：
   - 在 [`web/head2d.js`](file:///Users/kael/Projects/zoetrope/web/head2d.js#L637-L716) 新增 5 段式 360° 视角路由：`0° front (0~35°)` → `60° three_quarter (35~74°)` → `90° side_90 (74~112°)` → **`135° back_three_quarter (112~152°, mirror_for_negative_yaw=true, has_dynamic_expressions=false)`** → `180° back (152~180°)`，16 格转盘每格误差 `<= 22.5°` 且 `135°` 头发自然绘于 3D 后背前方。
   - 通过 [`contracts/build_2d_head_pack.py`](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 为 **公主 Kaelina（双发型：`high_ponytail` 1024×1472 含戴帽低马尾压发 `hair_back_hat_tucked.png` + `waist_long` 1024×1664 通用 Shader 压发）** 与 **小安 Xiaoan（无耳银发短发 + 独立 135° 后 3/4 狐耳）** 同步构建并注册 5 视角头模资产包。
3. **验证结论**：
   - 5 视角 360° 连续性核验图（`scratch/five_view_360_continuity.png`）：公主高马尾（`y=[155,1329]`）、公主及腰长发（`y=[161,1499]`）、小安短发+狐耳（`y=[147,847]`）颅顶线与下颌线 5 视角全齐平、零裁边；
   - `/opt/homebrew/bin/node --check web/head2d.js web/player.js web/shaders.js` 通过；
   - `.venv/bin/python -m unittest Tests/test_kaelina_head_and_cel_parity_026.py Tests/test_kaelina_dual_hair_web_026.py Tests/test_multiview_head_pack_024.py Tests/test_turntable_and_multi_action_web.py Tests/test_hybrid_2d_head_web.py Tests/test_neck_sway_rig_frontend.py -v`：**35/35 OK (`74.106s`)**；
   - 本地预览台 `http://127.0.0.1:18090/` 在线运行（端口 `18090` 已由 `server.py` 占用提供服务）。

### 公主原版贵气五官还原与 6.5 头身比精调记录（纯 2D 零重烘，服装未改动）
1. **原版母版五官直接提取复刻**：
   - 在 [`contracts/build_2d_head_pack.py`](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py) 新增 `sync_kaelina_original_expressions_from_master`，直接从公主正脸定稿母版提取/4×超采生成原版直通道透明贴片并同步至 `assets/expressions/kaelina/`：
     - `iris.png`（256×256）：冷烟紫宝石虹膜 + 深炭紫虹膜外环 + 纯白高光（`bright_hl=1077`）；
     - `eye_lash_open.png`（256×192）：浓黑微挑眼尾上眼线 + 原版双眼皮折痕 + 平直克制下眼睑（`semi_med_lum=51.3`，零白边）；
     - `brow_neutral.png` / `brow_regal.png`（256×96）：4× 超采低位利落平直微扬御姐眉；
     - `mouth_neutral.png` / `mouth_regal.png`（256×128）：原版柔润玫瑰桃唇色 + 下唇高光与冷灰褐下唇影（`semi_med_lum=169.7`）。
   - 校准正面与 3/4 五官锚点（眼距修正至 `425 / 599`，眉位压低至 `brow_y=508px` 贴近眼睑，`mouth_center=[512.5, 700]`）；将正面 `face_head` 腮红权重由 `0.24` 降至 `0.04`（清透瓷白质感）。
2. **前端去冗余腮红/双折痕 + 默认头身比收回 `6.5`**：
   - [`web/head2d.js`](file:///Users/kael/Projects/zoetrope/web/head2d.js)：公主在 `neutral / regal` 默认态不额外叠加 `blush_soft`（保留 `shy / smile` 脸红），并在使用母版提取睫毛贴片时跳过重复绘制程序双眼皮线；
   - [`web/expressions.js`](file:///Users/kael/Projects/zoetrope/web/expressions.js)、[`web/player.js`](file:///Users/kael/Projects/zoetrope/web/player.js) 与 `assets/heads_2d/kaelina/head_2d_spec.json`：默认头身比由 `6.1` 收回至 **`6.5`**（`head_scale_calibration: 1.04`），修长高挑感回归。
3. **验证结论**：
   - `/opt/homebrew/bin/node --check web/expressions.js web/head2d.js web/player.js` 语法通过；
   - `.venv/bin/python contracts/build_2d_head_pack.py --character kaelina --build-multiview` 重建通过（exit 0），复核 `scratch/kaelina_prod_head_preview.png` 及全部 4 张五官贴片无白边、无杂点；
   - `.venv/bin/python -m unittest Tests.test_unified_hd_pipeline.TestHybridExpressionPack Tests/test_kaelina_head_and_cel_parity_026.py Tests/test_kaelina_dual_hair_web_026.py Tests/test_turntable_and_multi_action_web.py Tests/test_hybrid_2d_head_web.py Tests/test_neck_sway_rig_frontend.py -v`：**30/30 OK (`50.975s`)**；
   - 本地预览台 `http://127.0.0.1:18090/` 后台常驻运行中（`task-2989`）。

### 补充修复与验收记录（2026-12-17 · 跨体型上撩通用回退 & 公主默认上衣/吊带 `hem_lift_1..5` 增量重烘）
- **根因修复**：
  1. `garments/state_engine.py` (`set_garment_state`)：在网格不携带 `.npz` 布料键（如非小安体型 `kaelina_curvy`）时，回退 `get_state_shape_key_weights(..., use_cloth_morphs=False)`，修复跨体型时盲读小安 `.npz` 键名导致所有 `hem_lift_1..5` / `drop_*` / `waist_tilted_hem_peek` 权重归零冻在 `worn` 的 Bug。
  2. `garments/character_profiles.py` (`KAELINA_LAYERS`)：补齐公主默认 `top_fitted` 与 `inner_top_camisole` 的 `hem_lift_1..5` 及肩部滑落（`left_shoulder` / `right_shoulder` / `arm_crook` / `half_off`）状态清单。
- **验证结论**：
  - 单元测试：`.venv/bin/python -m unittest Tests/test_cloth_morphs.py Tests/test_affordance_axes.py Tests/test_wardrobe_expansion.py` → `32/32 OK (0.461s)`，新增 `test_set_garment_state_cross_body_analytical_fallback_when_cloth_keys_absent` 回归覆盖。
  - 增量重烘：`kaelina_full_body_turntable_360` 完成 `--only-layers inner_top,bottom,top --skip-existing-atlases --force-prefixes ...`（`uv_ok=True`，保留全部 16 帧 `projected_head_bones` 与 `head_anchors_2d`）。
  - 像素差异实测（`worn` vs `hem_lift_1..5` 全部由原先 `0px` 恢复单调递增）：
    - `top_fitted`：`60,798 → 62,720 → 63,693 → 63,998 → 64,396 px`
    - `bottom_skirt_a_line`：`78,690 → 94,242 → 103,740 → 111,321 → 117,191 px`（`waist_tilted_hem_peek: 242,608 px`）
    - `inner_top_camisole`：`60,501 → 62,375 → 63,166 → 63,246 → 63,299 px`
    - `top_puff_sleeve` / `top_sailor_blouse` / `dress_camisole_mini` / `bottom_skirt_pleated_long` / `bottom_skirt_pencil` / `inner_top_tube_top` 全部恢复单调变化并通过渲染抽检。
