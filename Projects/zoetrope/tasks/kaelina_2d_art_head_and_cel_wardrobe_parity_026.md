---
id: kaelina_2d_art_head_and_cel_wardrobe_parity_026
title: Stage 4B：公主 Kaelina 2D 精绘头模双发型与手绘赛璐璐衣橱全量齐平
status: in_review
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
