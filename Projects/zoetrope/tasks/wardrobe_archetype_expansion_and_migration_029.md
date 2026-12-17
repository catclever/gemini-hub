---
id: wardrobe_archetype_expansion_and_migration_029
title: 多版型衣橱扩充与物理引擎横向迁移实测（长裤接入+抹胸/水手服/包臀裙/吊带连衣裙）
status: completed
priority: high
tags:
- wardrobe
- cloth-sim
- archetype-migration
- 640p-reel
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# 多版型衣橱扩充与物理引擎横向迁移实测（长裤接入+抹胸/水手服/包臀裙/吊带连衣裙）

## 任务目标与背景
基于 #021 定稿的多版型物理与连续刻度架构，实测横向迁移扩展以下 5 件跨版型服装（接入 1 件库存部件 + 新增 4 件全覆盖多版型）：
1. 接入库中已有 `bottom_trousers`（修身长裤，`separates_bottom`，接入 HD 贴图 + `waist_unbutton/mid_thigh/knee_ankle` + 小安 `bottom` 变体）。
2. 新增 `inner_top_tube_top`（无肩带抹胸内搭，`strapless_band`，含 `hem_lift_1..5` 上撩至脖子 + `strapless_drop` 下滑露胸 + Cloth 物理）。
3. 新增 `top_sailor_blouse`（水手服短袖上衣，`pullover_top`，直接迁移 `hem_lift_1..5` 0-100% 撩至脖子 + `shoulder_slip` + `compressed` + Cloth 物理）。
4. 新增 `bottom_skirt_pencil`（高腰包臀窄裙，`separates_bottom`，直接迁移 `hem_lift_1..5` 0-100% 贴胯收腰 + `idle_breathe` 垂臂零穿模 + `waist_slide` + Cloth 物理）。
5. 新增 `dress_camisole_mini`（吊带连衣短裙，`one_piece`，跨上身+下摆连续一体网格，支持 `hem_lift_1..5` 垂臂防穿模 + `shoulder_slip` + 前端选穿连衣裙时自动隐去 `bottom`）。

包含 3D 部件构建、Studio Cel HD 贴图、Blender Cloth 轨迹与零穿模检测、全身/特写 640p 增量 Metal GPU 烘焙与前端联合测试。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (多版型衣橱扩充 · 1 库存接入 + 4 新增跨版型 + 双机位 640p 增量烘焙)

1. **部件构建与 HD 赛璐璐贴图**：
   - `parts/part_spec.py` 扩展至 29 个规范部件；`parts/build_parts.py` 导出 4 件全新 3D 服饰 GLB（`inner_top_tube_top`, `top_sailor_blouse`, `bottom_skirt_pencil`, `dress_camisole_mini`），`assets/parts/parts_index.json` `part_count=29`（零权重顶点=0，骨骼权重<=4）。
   - `garments/hd_sheets.py --only-part wardrobe_new5 --character all` 为 `xiaoan` 与 `kaelina` 生成 `bottom_trousers` + 4 件新装共 `10` 套 `1024x1024` 赛璐璐 HD 贴图及 `10` 套零自发光（`glow_max=0`）表面材质图。
2. **Blender `CLOTH` 物理迁移与垂臂碰撞校验 (`garments/cloth_sim.py`)**：
   - `inner_top_tube_top`（`strapless_band`）：二段避胸下滑轨迹直接捕获 `state_drop_peek` / `state_drop_half` / `state_strapless_drop` 及 `hem_lift_1..5`（`uv_ok=True, zero_clip=True`）。
   - `top_sailor_blouse`（`pullover_top`）：复用二段撩起轨迹至脖子根与单双肩半褪（`max_disp <= 0.375m, uv_ok=True, zero_clip=True`）。
   - `bottom_skirt_pencil`（`separates_bottom`）：直接迁移手风琴纵褶收腰与 `idle_breathe` 垂臂实时碰撞（`|x| <= 0.188m, uv_ok=True, zero_clip=True, posed_idle_zero_clip=True`）。
   - `dress_camisole_mini`（`one_piece`）：一体式裙身兼顾肩滑落与下摆撩至腰间（`|x| <= 0.1882m` at 100%, `uv_ok=True, zero_clip=True, posed_idle_zero_clip=True`）；`web/player.js` 实现穿戴连衣裙时自动保存并隐藏 `bottom` 槽位。
   - 对比图见 `assets/parts/wardrobe_new4_comparison_sheet.jpg`（全 11 件物理部件 `all_uv_ok=True | all_zero_clip=True`）。
3. **双机位 640p 增量烘焙与全量回归**：
   - `xiaoan_full_body_idle_breathe`（`bottom,top,inner_top` 增量烘焙，1422.28s）：`schema=3.1`, `head_frames=16`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`；5 款变体完整写入 `layered_reel.json`。
   - `xiaoan_bust_closeup_idle_breathe`（`top,inner_top` 增量烘焙，1050.41s）：`schema=3.1`, `head_frames=16`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`。
   - 合并推广并清理临时 `.bak` 与 `_task_wardrobe` 后，联合回归 `.venv/bin/python -m unittest Tests.test_wardrobe_expansion Tests.test_cloth_morphs Tests.test_affordance_axes Tests.test_turntable_and_multi_action_backend Tests.test_turntable_and_multi_action_web Tests.test_phase22_bust_and_hat_sandwich Tests.test_hybrid_2d_head Tests.test_garment_states Tests.test_hd_multistage Tests.test_phase23_polish.TestFix4CleanConsoleIndexesAndAddendum2VariantParity.test_manifest_v3_variants_emit_both_id_and_variant_id -v && node --check web/player.js` 通过 **79/79 tests OK (2.955s)**，预览服务 `http://127.0.0.1:18090/` 确认 `HTTP_STATUS=200`。
