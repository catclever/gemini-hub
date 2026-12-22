---
id: arm_proportion_dqs_skinning_and_weight_isolation_045
title: 动作变形止血 Phase 1：公主上臂比例校准、DQS 双四元数蒙皮与上衣权重隔离
status: completed
priority: high
tags:
- rigging
- skinning
- dqs
- mannequin
- live-2.0
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 动作变形止血 Phase 1：公主上臂比例校准、DQS 双四元数蒙皮与上衣权重隔离

## 任务目标与背景
Phase 1 动作变形止血（素体上臂比例 + DQS 双四元数蒙皮 + 上衣权重隔离 + 上臂碰撞体校准）：
1. 校准 mannequins/body_presets.json 中 kaelina_curvy 叠加过度的 5 个上臂缩减滑块，使上臂中下段围度恢复至自然纤细且不小于小臂的 21-23 cm（保持 V1.3 胸/腰/臀/肩/颈定标与 13,380 顶点同拓扑/UV 哈希不变），在 mannequins/build_mannequins.py _measure_mannequin_metrics 增加上下臂宽/围度质检门禁，并开启 Armature use_deform_preserve_volume = True。
2. 将 web/live_gbuffer.js（LIVE_GBUFFER_VERT_SRC 及配套 CPU 蒙皮路径）从纯线性蒙皮 LBS 升级为双四元数蒙皮 DQS（带半球符号对齐），完全兼容 #032/#034/#037/#043 形态键、u_torsoAnchorMats[3]、u_lowerAnchorMats[4]、XPBD u_hasSkin=0 与 <=8 采样器铁律，消除抬肩/弯肘/拧腕 37%-79% 体积塌陷。
3. 在 parts/build_parts.py k-NN 权重传递增加「手臂 vs 躯干」隔离保护并开启 use_deform_preserve_volume = True，消除水手服/泡泡袖/开衫/文胸 511-1,049 胸腹顶点串入上臂权重及袖子粘连 Spine2。
4. 调整 web/live_cloth_xpbd.js buildFullBody14EllipsoidColliders 过粗的上臂碰撞体下限（原 4.28cm+5mm 达实际臂宽 2 倍），贴合真实纤细上臂。
5. 重新导出受影响的素体与 Live 2.0 部件 GLB，补齐单测并回归验证。
参考规范：kb/zoetrope_stage1_mannequin_and_rig_spec.md, kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md, kb/zoetrope_live_xpbd_universal_cloth_anticlip_and_zoned_morph_blend_spec.md, kb/zoetrope_cascade_interlayer_shell_clearance_spec.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Phase 1 动作变形止血 · 素体校准 + DQS 双四元数蒙皮 + 权重隔离)

1. **公主 `kaelina_curvy` 上臂比例校准与臂围质检门禁 (`mannequins/body_presets.json`, `mannequins/build_mannequins.py`)**：
   - `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python mannequins/build_mannequins.py --preset all`（exit 0，双体型同拓扑 `V=13380`、`uv_sha256=16cc1fc0...`、`face_topology_sha256=2ed8e59f...` 全量保真）：
     - `kaelina_curvy` 上臂中段宽 `4.27 -> 6.99 cm`（围度 `14.42 -> 22.16 cm`，截面圆润度 `0.9043`）；上臂中下段宽 `3.39 -> 6.79 cm`（围度 `12.49 -> 21.68 cm`，`min_circ=21.24 cm`）；上臂/近端小臂宽比 `0.49x -> 1.0163x`（`arm_proportion_guard.valid=True`）。
     - V1.3 曲线零偏移：身高 `1.7229m`，上/下胸围 `87.4 / 65.6 cm`（`+21.79 cm`），腰 `58.4 cm`，臀 `88.9 cm`，颈宽 `7.28 cm`；已开启 `use_deform_preserve_volume = True`。
2. **Live 2.0 升级双四元数蒙皮 DQS + 上臂碰撞体校准 (`web/live_gbuffer.js`, `web/live_cloth_xpbd.js`)**：
   - `LIVE_GBUFFER_VERT_SRC` 及 XPBD CPU 蒙皮全面切换为带半球符号对齐的双四元数蒙皮（DQS），兼容 `#032`/`#034`/`#037`/`#043` 形态键、上下宿主骨骼重锚定及 Pass 1 `<= 8` 采样器铁律；实测 50/50 关节截面保持率：抬肩 90° `70.7% -> 100.0%`、抬肩 125° `46.2% -> 100.0%`、弯肘 145° `30.1% -> 100.0%`、拧腕 92° `69.5% -> 100.0%`。
   - 上臂 GPU 碰撞体安全下限由 `0.041 * scaleH` 下调至 `0.026 * scaleH`，由拟合胶囊主导（公主 `4.29 cm` < 小安 `5.02 cm`），坐姿披风 `0` 穿模。
3. **上衣/内衣手臂 vs 躯干权重隔离 + 物理褶皱重导 (`parts/build_parts.py`, `garments/cloth_sim.py`, `assets/live_parts/`)**：
   - 修复 `garments/cloth_sim.py` `_load_module` 历史遗留 3 参调用崩溃；双角色重导 `body_base` + `underwear_bralette / top_sailor_blouse / top_puff_sleeve / outerwear_cardigan`，并同步刷新公主 3 件上衣 `.npz` 物理褶皱缓存（`all_uv_ok=True`, `all_zero_clip=True`, `cloth=True`, `morphs=19/19/6`）。
   - 8 份重导 GLB 逐壳层实测权重串扰全部归零：公主 `underwear_bralette` `522 -> 0`、`top_sailor_blouse` 胸腹 `1168 -> 0` / 袖子 `906 -> 0`、`top_puff_sleeve` 胸腹 `963 -> 0` / 袖子 `1168 -> 0`、`outerwear_cardigan` 胸腹 `574 -> 0` / 袖子 `1308 -> 0`；小安全 4 件 `0`。
4. **单次单测与回归验证（总计 43/43 PASS）**：
   - 新增专项单测 `.venv/bin/python -m unittest -v Tests/test_arm_dqs_and_weights_045.py`：**6/6 OK (0.938s)**；
   - 既有 5 套核心回归（`test_mannequins`、`test_live_zoetrope_028`、`test_live_zoetrope_032`、`test_live_xpbd_cloth_037`、`test_universal_ankle_fold_043`）：**37/37 OK**。
   - 待用户打开本地舞台目视验收后标记 `completed` 并推进 `#046`。

### 回归修复补充验收（左臂水平硬切口 + 吊带穿模 + 站姿裙摆防蹭手）

1. **左臂水平硬切口根因修复 (`web/live_gbuffer.js`)**：
   - 查实为 `LIVE_GBUFFER_FRAG_SRC` `classifyBodyPartId(uv)` 中 `HEAD_FACE` UV 盒 `(0.641, 0.149, 0.994, 0.818)` 与左臂/左手 UV 重叠，致 `hm08` `351` 个左臂顶点在 `v_bl=0.818` 处被误标 `partId=1.0` 并在 3D 动漫头模式被 Pass 1 丢弃（与 DQS 无关）。
   - 引入 `v_restY` / `v_restYNorm` 三维高度消歧（3D 头模式 `< u_bodyHeadCutY` 与 2D 头模式 `< 0.82` 均不再误判为 `HEAD_FACE`），双体型左臂误判顶点数均从 `351 -> 0`。
2. **公主其余 5 件上装物理缓存与 `#030` 级联间隙重导 (`assets/live_parts/kaelina_curvy/`)**：
   - 补刷并重导 `inner_top_camisole` (`morphs=14, cloth=True`)、`inner_top_tube_top` (`morphs=16, cloth=True`)、`top_fitted` (`morphs=17, cloth=True`)、`dress_camisole_mini` (`morphs=16, cloth=True`)、`outerwear_cloak` (`morphs=2, cloth=True`)，消除旧 Dec 17 GLB 与新 `underwear_bralette` 之间的肩带/领口穿模。
3. **站姿伞裙防蹭手 (`web/live_cloth_xpbd.js`)**：
   - `buildGarmentAwareHandIkColliders` 新增站姿专属 `standing_skirt_flare` 椭球（`sitFactor <= 0.15` 生效，`sit_idle` 零干扰），引导待机双手指尖自然绕开 A 字裙摆两侧。
4. **单次全量回归**：`.venv/bin/python -m unittest -v Tests/test_arm_dqs_and_weights_045.py Tests/test_live_zoetrope_028.py Tests/test_live_zoetrope_032.py Tests/test_live_xpbd_cloth_037.py Tests/test_live_xpbd_integration_037.py Tests/test_universal_ankle_fold_043.py`：**45/45 OK (8.363s)**。
