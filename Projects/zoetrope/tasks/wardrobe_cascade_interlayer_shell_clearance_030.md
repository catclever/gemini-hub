---
id: wardrobe_cascade_interlayer_shell_clearance_030
title: 全服装层级联壳层防穿模治理（静态基础层 + 层间 BVH 外推 + 压缩态同步）
status: completed
priority: medium
tags:
- garments
- clearance
- baking
- quality
session: conversation://98ada367-14e8-46c9-8be2-a4eaa6df5f19
---

## 任务目标与背景
在 `#026` 公主 `top_fitted`（马甲）穿模深度排查期间，对公主（`kaelina_full_body_turntable_360`）与小安（`xiaoan_full_body_turntable_360`）全衣橱相邻穿戴层做了全量逐像素深度（Reverse-Z + WebGL2 `depthBias`）交叉审计，发现整个服装栈存在 3 类同类系统性壳层穿模隐患，需要统一治理并供后续 `#028` 实时骨骼引擎直接继承复用：

## 3 类实测问题清单
1. **无形变键的静态基础层跳过贴体防穿模**：
   - `garments/bake_layered_reels.py` 当前将 `clamp_object_basis_outside_body_bvh` 放在 `if shape_states:` 分支内部，导致仅有 `worn/removed` 的静态层（`underwear_top`、`underwear_bottom`、`legwear`、`footwear`、`neckwear`、`gloves_wrist`）从未执行基底防穿模外推。
   - **实测穿透像素**：公主背面 `underwear_top` 双肩带陷入肩胛骨（`103 px`）、护腕/项圈边渗肤（`11–47 px`）；小安 `underwear_top`（`164 px`）与 `underwear_bottom`（`120 px`）背面/侧面穿皮。
2. **外层仅对裸体 `body_bvh` 外推，缺少「内到外级联层间 BVH 壳层外推」**：
   - 当内层带有 3D 凸起部件（胸口蝴蝶结、细肩带、泡泡袖肩褶、抹胸上沿）时，单靠对裸体的固定径向余量无法阻止内层戳穿外层。
   - **实测穿透像素（含 WebGL2 深度偏置后仍可见）**：
     - `top_sailor_blouse_compressed` → `outerwear_cardigan`：水手服胸口蝴蝶结与肩边直接戳穿闭合开衫前胸（`672 px`）；
     - `top_puff_sleeve_compressed` → `outerwear_cardigan`：压缩态泡泡袖肩褶依然戳穿开衫肩袖（`518 px`）；
     - `top_fitted` → `outerwear_cardigan`：马甲肩带戳穿开衫肩缝（`108 px`）；
     - `underwear_top` → `inner_top`：双层细肩带在 3/4 侧面互相穿插（公主 `72 px`、小安 `428 px`）；
     - 轻微边缘残余：`inner_top_tube_top` → `top_fitted`（背面腋角 `18 px`）、`inner_top` → `dress_camisole_mini`（前领角 `10 px`）、`underwear_bottom` → `bottom_shorts`（后臀缝 `6 px`）。
3. **`garments/state_engine.py` 动态态余量与烘焙器新分层余量未同步**：
   - `PART_AFFORDANCE_SPECS[pid]["min_clearance_m"]` 仍沿用旧值（上衣 `0.0085`、斗篷 `0.0110`、裙装 `0.0065`），且 `bottom_skirt_a_line` / `bottom_skirt_pleated_long` 在 `mid_thigh` 状态各有 `1–2` 个裙摆顶点轻微负间隙（`zero_clip=False`）。

## 核心范围与交付验收清单
- [ ] 将 `clamp_object_basis_outside_body_bvh` 移出 `if shape_states:`，对所有非饰品/非头发类贴身层统一生效（含 `underwear_*`、`legwear`、`footwear`、`neckwear`、`gloves_wrist`）
- [ ] 在 `garments/state_engine.py` 与 `garments/bake_layered_reels.py` 新增**内到外级联层间 BVH 壳层外推（Cascade Inter-Layer Shell Clamp）**：`body → underwear → inner_top → top/dress → outerwear` 与 `body → underwear_bottom / legwear → bottom / footwear`
- [ ] 增强 `top_sailor_blouse` 与 `top_puff_sleeve` 的 `state_compressed` 压缩态（压平胸口蝴蝶结与肩褶至 `outerwear_cardigan` 内壳之下），并视需要微调 `outerwear_cloak` 侧翼对前臂的避让余量
- [ ] 同步抬升 `state_engine.py` 中动态半褪/退至大腿态 `min_clearance_m`，消除 `bottom_skirt_*` `mid_thigh` 残余穿模，实现全状态 `zero_clip=True`
- [ ] 增加自动化层间深度穿透巡检单测（复用 4 视角深度差扫描），确保全部现实穿戴组合 `webgl_vis == 0` 后，按需重烘受影响角色灯筒或接入 `#028` 实时引擎

## 交接上下文
- 源于 `#026`（`kaelina_2d_art_head_and_cel_wardrobe_parity_026`）验收期间对全衣橱穿模的深度审计；用户选择先按 Option B 收口 `#026`，将本系统性治理归入本任务单独立项推进。
- 可视化对比参考图：见原排查会话 `scratch/wardrobe_layer_audit.png`。

## 验证结论（2026-12-17 · 双体型全 38/38 相邻层零穿透 + 65/65 生产回归）
1. **核心落地模块**：
   - `garments/state_engine.py`：
     - 新增统一基底余量表 `get_basis_clearance_for_layer`、常量契约（`NON_BODY_CONFORMING_LAYER_IDS` / `TUCKED_TOP_PART_IDS` / `COMPRESSED_UNDER_OUTERWEAR_PART_IDS` / `CASCADE_INNER_DEPENDENCIES`）及 `expand_cascade_build_layer_ids`。
     - 新增 `clamp_object_basis_outside_inner_shell_bvh`（Pass 1 邻点+内射 + Pass 2 `ray_standoff=0.080m` 反向三角面外推 + Pass 3 `ctx.bone_segments` 抗凹角有限次 `BVHTree.overlap` 消除 + `ref_world_coords` 累计版型保真上限 + 尾置体表保底）及双链分离编排器 `apply_cascade_interlayer_shell_clamps`（保留 Phase 2.1 高腰束衫契约，含 Stage 1 `inner_top_tube_top` 腋下 `51.3mm` 异常凸刺一次性回收，可供 `#028` 实时引擎直接调用）。
     - 强化 `_deform_puff_sleeve_compressed`（消除泡泡袖 `54.88mm` 后肩褶与水手服 `145.21mm` 领片外角残余）并新增经体表钳制的耦合键 `state_collar_loose_compressed`。
     - 同步抬升 `GARMENT_STATE_SPECS` / `PART_AFFORDANCE_SPECS` `min_clearance_m`，补齐 `mid_thigh`/`knee_ankle` 4-pass 钳制与 `state_strapless_drop` `(0.35, 0.70)` 弦长清零。
   - `garments/bake_layered_reels.py`：升级为 `Pass A (全贴身静态/动态层基底 body_bvh 外推) → Pass B (双链级联外推 + 顺次 Shape Keys) → Pass C (全层 UV/零穿模验收)`，增量 `--only-layers` 自动补建所需内层参考网格。
   - `Tests/test_cascade_shell_clearance_030.py`：5 项纯 Python 契约测试 + 2 项双体型 Blender `bpy` 全衣橱几何/版型保真/4 视角 Reverse-Z WebGL2 深度穿透自动化审计。
2. **质量实测证据**：
   - **双体型 Blender 全衣橱三重门禁实测**（`CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python -m unittest Tests/test_cascade_shell_clearance_030.py -v`）：**`7/7 OK (192.795s)`**
     - `kaelina_curvy` 与 `xiaoan_full` 全部静态基础层（`underwear_top/bottom`、`legwear`、`footwear`、`neckwear`、`gloves_wrist`）及全部动态/组合态（含 `bottom_skirt_*` `mid_thigh`、`inner_top_tube_top` `drop_peek`、`collar_loose_compressed`）均达成 `uv_invariant_passed=True` 且 `zero_clip_passed=True`（0 穿皮顶点）。
     - 双体型全部 **38/38 组相邻服装组合**（公主 19/19 + 小安 19/19）均达成 **`3d_clips = 0` 且 4 视角（0°/45°/90°/180°）Reverse-Z WebGL2 `interior_vis = 0`**（原水手服×开衫 `672 px`、泡泡袖×开衫 `518 px`、内衣×吊带 `428/72 px`、马甲×开衫 `108 px` 等全部归零）。
     - Phase 2.1 高腰束衫契约与逐顶点版型保真上限（`inner_top<=13.5mm, bottom<=10.5mm, footwear<=12.5mm, top<=18.0mm, outerwear<=19.0mm`）全部通过。
   - **合并后全量生产回归**（`ZOETROPE_SKIP_BPY_TESTS=1 .venv/bin/python -m unittest Tests/test_cascade_shell_clearance_030.py Tests/test_cloth_morphs.py Tests/test_affordance_axes.py Tests/test_wardrobe_expansion.py Tests/test_garment_states.py Tests/test_hd_multistage.py Tests/test_kaelina_head_and_cel_parity_026.py -v`）：**`65/65 OK (skipped=2, 47.709s)`**（与同期 `#031` 变更 100% 兼容，无冲突）。
3. **交付与知识沉淀**：
   - 合并推广完成并已清理全部 `_task_030` 草稿与 `.bak.py` 临时备份；
   - 已通过 `knowledge-manager` 沉淀架构规范 `kb/zoetrope_cascade_interlayer_shell_clearance_spec.md` 供 `#028` 实时引擎直接继承复用。
