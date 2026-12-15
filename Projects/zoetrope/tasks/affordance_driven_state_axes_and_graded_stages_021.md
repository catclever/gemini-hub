---
id: affordance_driven_state_axes_and_graded_stages_021
title: 版型能力驱动动态状态轴与全品类多级渐进档位体系
status: completed
priority: medium
tags:
- zoetrope
- wardrobe
- garment-states
- affordance
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# 版型能力驱动动态状态轴与全品类多级渐进档位体系

## 任务目标与背景
将衣着状态系统从“按槽位硬编码”升级为 **「版型能力驱动（Affordance / 动作轴）+ 单 Shape Key 多级程度采样」**，使不同物理版型的衣服自动呈现各自合理的精细档位与渐变程度，同时扩展内搭、内衣、过膝袜、鞋/手套/头饰等全品类精细档位。

### 1. 版型能力轴体系（Affordance-Driven State Axes）
每件 3D 单品在 `parts/part_spec.py` 与 `garments/state_engine.py` 中声明自身支持的物理动作轴（`affordances` / `state_axes`），而非由槽位写死：
- **`front_opening`（前开襟轴）**：适用于开衫、夹克、衬衫、大衣（新增 1 件前开襟外套原型如 `outerwear_cardigan` 以验证与披风的差异）→ `closed`（扣紧）→ `collar_unbuttoned`（领口解扣）→ `slightly_open`（微敞）→ `wide_open`（完全敞开）。
- **`clasp_drape`（领扣披挂轴）**：适用于斗篷、披风（`outerwear_cloak`）→ `clasped`（系扣）→ `draped_loose`（松扣微敞）→ `one_shoulder`（单肩垂坠）→ `removed`（不出现前襟解扣）。
- **`hem_lift`（下摆撩起轴 · 多级程度采样）**：适用于套头衫、A字裙/百褶裙、吊带等 → 单一满幅度 `state_hem_lifted` Shape Key 按 `graded_samples: [0.35, 0.65, 1.0]` 自动烘焙出 `hem_lift_1`（轻撩 35%）、`hem_lift_2`（中撩 65%）、`hem_lift_3`（高撩 100%）三档渐变。
- **`shoulder_slip`（肩部滑落轴）**：适用于泡泡袖、吊带、文胸、开衫 → `worn` → `left_shoulder` / `right_shoulder`（左右独立单肩滑落）→ `both_off_shoulder`（双肩滑落）→ `arm_crook`（挂肘）。
- **`waist_slide`（腰头褪下轴）**：适用于短裙、短裤、长裤、底裤 → `worn` → `waist_tilted`（腰头斜滑）→ `mid_thigh`（褪至大腿）→ `knee_ankle`（褪至膝弯/脚踝）。
- **`tube_slide`（筒状下滑轴）**：适用于过膝袜、长手套 → `pulled_up`（拉直）→ `slouch_one`（单只滑落）→ `slouch_both`（双只堆叠）→ `ankle_bunched`（堆叠脚踝/手腕）。
- **`soft_compress`（软体受压轴）**：保留泡泡袖在披风下压扁与狐耳在帽檐下压伏，并支持扩展狐耳羞怯飞机耳等情绪形态。

### 2. 烘焙与前端动态 UI 升级
- `garments/bake_layered_reels.py`：支持按 `graded_samples` 单 Shape Key 多采样点增量烘焙，并在 `layered_reel.json` 写入每件单品的 `state_axes` 元数据，严格维持全态 `uv_identical=True`、`clipping_vertex_count=0` 与锁定 Reverse-Z 深度范围。
- `web/layered.html` & `web/layered_player.js`：前端根据 `manifest.layers[id].state_axes` 动态生成对应档位按钮组与程度滑块（例如外套切换披风 vs 开衫时自动切换可用状态集），零硬编码。

### 3. 验收标准
- 新增前开襟外套原型与全品类多轴 Shape Key 烘焙验证报告（全态 `uv_identical=True`、`clipping_vertex_count=0`）。
- 生成多轴/多程度对比审片图（重点展示：开衫微敞/完全敞开 vs 披风松扣、裙摆/上衣 35%/65%/100% 渐进撩起、内衣/过膝袜多档下滑）。
- 单元测试覆盖全量 `affordances` 解析、单 Shape Key 多采样点与前后端兼容。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 4. 状态空间防爆炸约束（公主评审确认）
- **星型互斥主轴（Mutually Exclusive Axes）**：围绕 `worn` 展开互斥分支（如短裙的 `撩裙分支` 与 `褪裙分支` 互斥，状态数线性相加而非笛卡尔积相乘），前端点击另一分支时自动归零原互斥轴。
- **白名单精选组合态（`allowed_combos`）**：仅对物理可共存且具高表现力的少量双轴组合（如开衫 `slightly_open + one_shoulder`、`wide_open + arm_crook`、短裙 `waist_tilted + hem_lift_1`）显式声明白名单，利用 Blender Shape Key 线性叠加增量烘焙，将单件复杂服装状态总数稳控在 6~10 个以内。
- **前置定稿步骤**：在编写新 Shape Key 与烘焙代码前，先完成「服装版型类型 × 物理操作轴 × 档位与互斥/组合契约」的正式规范定稿（可对齐 `xiaoan` 项目的服装分类与部位覆盖词表）。

### 5. 定稿规范文档（权威契约）
- 完整版型、操作轴、白名单组合与 `xiaoan-tamagotchi` 双向覆盖映射规范已落盘：
  - 设计文档：`~/.gemini/Projects/zoetrope/design/2026-12-11_garment_affordance_and_taxonomy_spec.md`
  - 知识库索引：`kb/zoetrope_garment_affordance_and_taxonomy_spec.md`
- 后续启动 `#021` 编码与增量烘焙时，严格以该 V1.0 规范为唯一 Schema 基准。

### 6. Phase 2.2 统一工作台对齐范围（2026-12-14 公主确认独占启动）
- **目标主战场**：直接落地至统一 640p 主工作台（`web/index.html` 抽屉 01、`web/player.js`、`web/styles.css`）及 Manifest v3.1 `layer.variants` 结构，不再改动已退化为跳转壳的旧 `web/layered.html`。
- **混合 2D 头模边界**：聚焦 3D 躯干与四肢全衣橱层（`outerwear` / `top` / `inner_top` / `underwear_top` / `bottom` / `underwear_bottom` / `legwear` / `gloves_wrist` / `footwear`），严格保留 Phase 2.2 三层帽发夹心、2D 飞机耳、MRT 层间接触阴影、16-bit Reverse-Z 深度拾取破口穿透与 8-sampler / `gl.depthMask(true)` 铁律。
- **双机位落地与新增对比原型**：新增前开襟开衫 `outerwear_cardigan`（注册为 `outerwear.variants` 第二款式，与 `outerwear_cloak` 现场演示同槽位切款式自动换动作轴），先在小安双机位（`xiaoan_full_body_idle_breathe` + `xiaoan_bust_closeup_idle_breathe`）全量增量烘焙并通过验收；公主侧先注册纯 Python Schema，待 `#026` 齐平时统一出图。

## 验证结论

### 1. 质量验证（Quality Verification）
- **25 件模块化部件与前开襟开衫原型**:
  - `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python parts/build_parts.py --part outerwear_cardigan` -> 导出第 25 件规范部件 `assets/parts/outerwear_cardigan/outerwear_cardigan.glb`（`V=2984 F=2817`, `parts_index.json` `part_count=25`），采用前中裂口门襟与 Phase 2.2 立体胸型贴合，同步产出 `outerwear_cardigan_{sheet,surface}_hd.png` 及翻折里衬 `outerwear_cardigan_open_{sheet,surface}_hd.png`（不覆盖任何既有手绘赛璐璐画纸）。
- **小安双机位 640p 全量增量烘焙（Manifest `schema_version: "3.1"`）**:
  - `xiaoan_full_body_idle_breathe`: `layers=18`, `verified_parts=14`, **`verified_states=85`, `total_clips=0`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`**（锁定 `z=[3.7044, 4.4301]`，完整保留 `head_2d_pack` 与 `head_anchors_2d`），生成 3×4 视觉审片对比图 `assets/layered_reels/xiaoan_full_body_idle_breathe/affordance_021_comparison_sheet.jpg`（12 宫格视觉复核通过）。
  - `xiaoan_bust_closeup_idle_breathe`: `layers=11`, `verified_parts=7`, **`verified_states=46`, `total_clips=0`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`**（锁定 `z=[3.7436, 4.1965]`，完整保留 `head_2d_pack` 与 `head_anchors_2d`）。
- **无损三方合并（`#021` + `#024` 并发改动共存）与单次合并后回归单测**:
  - 合并时自动检测到平行线 `#024`（360° 连续转盘 + 多动作库）在 `bake_layered_reels.py`、`web/index.html`、`web/styles.css`、`web/player.js` 的新增代码，已完整执行无损三方合并。
  - `.venv/bin/python -m unittest Tests/test_affordance_axes.py Tests/test_turntable_and_multi_action_backend.py Tests/test_turntable_and_multi_action_web.py Tests/test_multiview_head_pack_024.py Tests/test_phase22_bust_and_hat_sandwich.py Tests/test_hybrid_2d_head.py Tests/test_garment_states.py Tests/test_hd_multistage.py -v` -> **67/67 PASSED (`12.710s`)**（含 `#021` 16/16 + `#024` 全量前后端与多视角头包 + Phase 2.2/Hybrid 2D 头模回归全绿）；`node --check web/player.js` 通过。

### 2. 交付追踪（Delivery Trace）
- **合并提升（10 文件）**: `parts/part_spec.py`, `parts/build_parts.py`, `garments/state_engine.py`, `garments/character_profiles.py`, `garments/hd_sheets.py`, `garments/bake_layered_reels.py`, `web/index.html`, `web/player.js`, `web/styles.css`, `Tests/test_affordance_axes.py`（原文件完整留存为 `.bak.*`，零 `_task_021*` 残留）。
- **统一工作台新增能力**: 抽屉 01 新增 `#wardrobe-dynamic-axes-panel`（按当前款式动态切换动作轴与白名单组合）、`#xiaoan-exposure-telemetry`（实时展示 `xiaoan_status` 与 `body_topology.json` 暴露部位网格）以及 `window.ZoetropeStage.getXiaoanExposureState()` JS 接口；严格守住 `<= 8` 纹理单元、MRT `COLOR_ATTACHMENT1` 接触阴影、`gl.depthMask(true)` 与三层帽发夹心铁律。

### 7. 方案 A 物理真实度升级（公主评审确认：离线 Blender Cloth 布料解算重塑大变形半褪态）
- 针对评审反馈“衣服滑落物理效果不真实（几何解析公式硬掰缺少布料不可拉伸约束、重力堆叠褶皱与手臂挂住碰撞）”，启用 **方案 A（离线 Blender `CLOTH` 修改器 + 人体 `COLLISION` 真实物理模拟烘焙 Shape Key）**，重点重塑高表现力大滑落态（`top_puff_sleeve` 的 `one_shoulder` / `half_off` / `arm_crook`，`outerwear_cardigan` 的 `wide_open` / `arm_crook` / `wide_open_arm_crook`，以及裙装 `waist_tilted` / `mid_thigh`），先出 3D 解析公式 vs 真实布料对比审片图验证，再增量重烘入小安 640p 灯筒（前端运行时 0 性能损耗）。

## 验证结论 (Plan A 连续全员撩起 Trajectory + 640p 双机位增量烘焙)

1. **物理轨迹与无穿模校验**：
   - 执行 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python garments/cloth_sim.py --render-lift-compare`（原 `_task_lift` 轨迹验证，82.88s）：为 `top_puff_sleeve`、`top_fitted`、`bottom_skirt_a_line`、`bottom_skirt_pleated_long` 生成单次 34 帧 Blender `CLOTH` 碰撞轨迹采样（`20% / 40% / 60% / 80% / 100%` 对应 `hem_lift_1..5`），对比图 `assets/parts/cloth_lift_comparison_sheet.jpg` 确认 `100%` 实现全下摆完整撩起且 `all_uv_ok=True | all_zero_clip=True`。
2. **双机位 640p Metal GPU 增量烘焙与 2D 锚点保留**：
   - `xiaoan_full_body_idle_breathe`（`top,bottom` `hem_lift_1..5` 等增量更新，559.91s）：`schema=3.1`，`head_anchors_2d` 保留 16 帧，`uv_invariant_all_passed=True`，`all_states_zero_clip=True`。
   - `xiaoan_bust_closeup_idle_breathe`（`top` `hem_lift_1..5` 增量更新，289.59s）：`schema=3.1`，`head_anchors_2d` 保留 16 帧，`uv_invariant_all_passed=True`，`all_states_zero_clip=True`。
3. **合并与全量联合回归**：
   - 已合并推广 7 份正式文件（`garments/cloth_sim.py`, `garments/state_engine.py`, `garments/character_profiles.py`, `web/player.js`, `web/styles.css`, `Tests/test_cloth_morphs.py`, `Tests/test_affordance_axes.py`），无 `#024` 回归、零 `_task_lift` 残留、零 `.bak.*` 备份残留。
   - 最终单次联合运行 `.venv/bin/python -m unittest Tests/test_cloth_morphs.py Tests/test_affordance_axes.py Tests/test_turntable_and_multi_action_backend.py Tests/test_turntable_and_multi_action_web.py Tests/test_phase22_bust_and_hat_sandwich.py Tests/test_hybrid_2d_head.py Tests/test_garment_states.py Tests/test_hd_multistage.py -v && node --check web/player.js`：**69/69 tests OK (2.412s)**，前端 `node --check` 退出码 0。
   - 本地预览服务 `http://127.0.0.1:18090/` 确认持续在线（`HTTP_STATUS=200`）。

## 验证结论 (二段弧线 Cloth 物理升级：上装 100% 到脖子 / 下装 100% 到腰间 + 吊带内搭全档)

1. **物理参数与真实折痕校验 (`garments/cloth_sim.py --render-lift-compare`)**：
   - 修复原 `tension_stiffness=80.0` vs `pin_stiffness=3.0` 压过抓捏牵引且误锁上胸 (`zn >= 0.752`) 的问题；仅对 `LIFT_TRAJECTORY_TOKEN` 启用高可压缩软布参数（`tension_stiffness=12.0/14.0`, `compression_stiffness=1.5`, `bending_stiffness=0.24`, `pin_stiffness=12.0`）+ 二段线性弧线引导（`_guide_mid` @ f24 绕胸/臀，`_guide_target` @ f46..50 贴合脖子/腰间）。
   - **上装（`top_puff_sleeve`, `top_fitted`, `inner_top_camisole`）**：`100%` 全部分级抬升至脖子根（`z ~ 1.385..1.399m`，低于下巴 `1.4175m`），无论原领口高度，无肩带翘起。
   - **下装（`bottom_skirt_a_line`, `bottom_skirt_pleated_long`）**：新增纵向手风琴收褶引导，`100%` 收紧至腰间（`a_line z=[0.874, 1.008]m`, `pleated_long z=[0.832, 1.008]m`），完整露出安全裤与大腿，消除“重力口袋”与僵硬外飞环。
   - 7 件物理 `.npz` 与 `assets/parts/cloth_lift_comparison_sheet.jpg`（107.51s）达成 `all_uv_ok=True | all_zero_clip=True`。
2. **双机位 640p Metal GPU 增量烘焙与 2D 锚点保留**：
   - `xiaoan_full_body_idle_breathe`（`top,bottom,inner_top` 全 `hem_lift_1..5`，745.73s）：`schema=3.1`, `head_frames=16`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`。
   - `xiaoan_bust_closeup_idle_breathe`（`top,inner_top` 全 `hem_lift_1..5`，447.73s）：`schema=3.1`, `head_frames=16`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`。
3. **最终回归与服务在线**：
   - `.venv/bin/python -m unittest Tests/test_cloth_morphs.py Tests/test_affordance_axes.py Tests/test_turntable_and_multi_action_backend.py Tests/test_turntable_and_multi_action_web.py Tests/test_phase22_bust_and_hat_sandwich.py Tests/test_hybrid_2d_head.py Tests/test_garment_states.py Tests/test_hd_multistage.py -v && node --check web/player.js`：**69/69 tests OK (2.413s)**，前端 `node --check` 退出码 0，备份清理无残留，`http://127.0.0.1:18090/` 确认 `HTTP_STATUS=200`。

## 验证结论 (待机垂臂碰撞体与贴胯收褶 · 彻底消除手部穿模)

1. **物理碰撞与手部净空校验 (`garments/cloth_sim.py --parts bottom_skirt_a_line,bottom_skirt_pleated_long --render-lift-compare`)**：
   - 仅将 `LeftShoulder/LeftArm/LeftForeArm/LeftHand` 与 `RightShoulder/RightArm/RightForeArm/RightHand` 摆入 `idle_breathe` 第 0 帧垂臂位参与 Blender `CLOTH` 实时碰撞（腰臀Leg维持 rest 确保基态等价），并加入各向异性贴胯径向收缩（`scale_x = 0.54` / `0.48`）+ 两侧柔顺随臀垂落，消除“左右撑起”与“穿入前臂/手部”问题。
   - `bottom_skirt_a_line` (`hem_lift_5` `z=[0.854, 1.008]m`, `|x|<=0.191m`) 与 `bottom_skirt_pleated_long` (`hem_lift_5` `z=[0.812, 1.008]m`, `|x|<=0.194m`) 在 `51.91s` 内全部达成 `uv_ok=True | zero_clip=True | posed_idle_zero_clip=True`；[cloth_lift_comparison_sheet.jpg](file:///Users/kael/Projects/zoetrope/assets/parts/cloth_lift_comparison_sheet.jpg) 在待机垂臂姿态下实拍显示双臂/手掌与裙摆全程保留干净间隙。
2. **全身 640p 增量烘焙 (`xiaoan_full_body_idle_breathe`)**：
   - 仅增量重烘 `bottom`（`hem_lift_1..5` + `pleated_long` + `hem_lifted`，305.39s）：`schema=3.1`, `head_frames=16`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`；[affordance_021_comparison_sheet.jpg](file:///Users/kael/Projects/zoetrope/assets/layered_reels/xiaoan_full_body_idle_breathe/affordance_021_comparison_sheet.jpg) 第 7 格实测裙翼收拢贴胯、手部零穿模。
3. **最终回归与服务验证**：
   - 已合并推广 `garments/cloth_sim.py` 与 `Tests/test_cloth_morphs.py` 并清理临时 `.bak.py`。
   - `.venv/bin/python -m unittest Tests/test_cloth_morphs.py Tests/test_affordance_axes.py Tests/test_turntable_and_multi_action_backend.py Tests/test_turntable_and_multi_action_web.py Tests/test_phase22_bust_and_hat_sandwich.py Tests/test_hybrid_2d_head.py Tests/test_garment_states.py Tests/test_hd_multistage.py -v && node --check web/player.js`：**70/70 tests OK (2.450s)**，`HTTP_STATUS=200` (`http://127.0.0.1:18090/`)。
