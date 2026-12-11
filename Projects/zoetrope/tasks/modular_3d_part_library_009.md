---
id: modular_3d_part_library_009
title: Stage 2：构建标准挂点模块化 3D 发型与服饰部件库
status: completed
priority: high
tags:
- roadmap
- stage-2
- parts
- wardrobe
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# Stage 2：构建标准挂点模块化 3D 发型与服饰部件库

## 任务目标与背景
路线图 Stage 2（模块化部件模型库）：基于 Stage 1 标准骨骼挂点，建立可自由混搭的 3D 发型、服饰与配饰部件库。

### 核心目标与交付
1. **标准槽位与挂点契约**：定义 `hair_slot`、`headwear_slot`、`top_slot`、`bottom_slot`、`outerwear_slot`、`prop_slot` 的挂载变换、非重叠 UV 裁片区与布料物理顶点组（`Pin Group`）。
2. **首批基础廓形部件资产**：
   - 发型：长直发、双马尾、短发波波头（带发尾弹簧骨权重）；
   - 服饰：贴身上衣、蓬蓬袖上衣、A 字裙、百褶长裙、短裤/长裤、披风（带 `CLOTH` 物理参数模板）。
3. **防皮肤穿模机制**：为每件覆盖躯干/四肢的服饰部件附带 `body_occlusion_mask`（规范空间遮挡掩码），组合换装时自动隐藏被覆盖的素体皮肤面片。
4. **验收标准**：任意基模体型 + 任意「发型 × 上衣 × 下装」组合在 Blender 批量自动拼装零报错、UV 岛零重叠、基础摆动测试无穿模。

前置依赖：`base_body_parametric_mannequins`。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 补充架构约束（2026-12-10 拍板）：内衣独立 3D 薄壳部件
- **内衣不得烤死在素体皮肤底图上**：`#008` 素体网格只承载「Layer 0 纯净皮肤底图（含五官与 #013 伤痕锚点）」。
- **Layer 1 贴身内衣 3D 薄壳部件**：初始两件式打底内衣（见 `assets/concepts/concepts_index.json`）需在 `#009` 中作为独立贴身 3D 薄壳部件构建（上装/下装可独立拆分），预留变形/半褪接口以同时支持 `#013` 破损/湿水半透与 `#014` 肩带滑落/半褪/脱除。

### 架构实施要点（2026-12-10 确认）
- **模块目录**：`parts/{__init__.py,part_spec.py,build_parts.py,assemble.py}`、`assets/parts/`、`Tests/test_parts_library.py`。
- **7 大标准槽位契约**：对齐 `mannequins/rig_spec.py`（`hair_slot`、`headwear_slot`、`top_slot`、`bottom_slot`、`outerwear_slot`、`prop_slot`、`tail_slot`），统一正背双面可读局部 UV（左正右背）+ `1024×1024` 确定性非重叠合图区（`≥16px` gutter），同步服务 `#014` 分层独立画纸与 `#010` 重烘焙。
- **14 件首批部件**：4 发型（`hair_long_straight`、`hair_high_ponytail`、`hair_twintails`、`hair_short_bob_flick`）+ 兽耳尾饰（`headwear_fox_ears`、`tail_fox_fluffy`）+ 7 服饰（`top_fitted`、`top_puff_sleeve`、`bottom_skirt_a_line`、`bottom_skirt_pleated_long`、`bottom_shorts`、`bottom_trousers`、`outerwear_cloak`，带 `Pin Group`、`CLOTH` 物理模板、52 骨权重与 `body_occlusion_mask` 状态接口）+ 1 标定手持道具（`prop_teacup`）。
- **验收**：双体型（`xiaoan_full` / `kaelina_curvy`）× 多套组合批量拼装 0 报错、UV 0 重叠、摆动测试 0 穿模，输出 Metal GPU Cycles 审查图 `assets/parts/parts_review_sheet.jpg`。

- **双面着色 / 内衬纯色防翻折穿帮**：所有可活动服饰与内衣 3D 部件需自带内衬面片或双面材质（`Double-Sided` / 内衬纯色），避免肩带滑落、衣摆翻折或布料掀起时内侧透明穿帮。

## 验证结论
- **质量与功能验证（单次单测 + Blender 矩阵实测）**：
  - 单元测试：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests.test_parts_library_task_parts_009 -v` → **6/6 passed (0 errors, 0 failures, 0.031s)**（合并后代码与测试文件经 `cmp -s` 逐字节一致，零重复跑测）。
  - Blender 5.0.1 + Metal GPU 批量构建与 6 组双体型（`kaelina_curvy` × `xiaoan_full`）拼装矩阵验收：`build_parts.py`（14/14 部件 `1.03s` 出模）+ `assemble.py --verify-matrix --render-review --samples 28 --panel-size 512` → **`all_passed=True`，`parts=14/14`，`uv_overlaps=0 px`（最小安全边距 `33px >= 16px`），`clip_violations=0`（6/6 组合静息与摆动姿态均为 `0/0`），`body_vertex_count_preserved=True`（13,380 顶点完整保留）**，`#014` 遮挡状态钩子实测 `worn=770v -> half_off=436v -> removed=0v`。
- **交付与产物路径**：
  - 正式模块：`parts/{__init__.py,part_spec.py,build_parts.py,assemble.py}`、`Tests/test_parts_library.py`（5 份草稿已合并清理）；
  - 资产与审查图：`assets/parts/part_spec.json`、`assets/parts/parts_index.json`、14 件独立 `.glb`、6 组拼装 `.glb`、`assets/parts/assembly_verification_report.json`、`assets/parts/parts_review_sheet.jpg`（`2048×2112`，`METAL_GPU` 渲染 `20.24s`）。
  - 当前状态：`in_review`（待用户视觉确认审查图后正式闭环并沉淀 KB）。

### 复修验证补充（2026-12-11）
- **针对用户视觉反馈的 3 项精修**：
  1. **肩带贴合**：抽取共享辅助 `_add_surface_hugging_shoulder_straps`，以 5 束跨带向下 BVH 射线贴合真实锁骨/斜方肌表面（`top_fitted` 余量 `7.5mm`，`top_puff_sleeve` 宽肩片 `11.0mm`），消除肩带浮空；
  2. **全发型零秃头**：重做 `_add_scalp_dome`（基于真实颅腔中心与内向 BVH 射线保底 `+7.5mm` 贴合至后枕发际线）+ 为双马尾/高马尾增加 14 束后脑勺收拢发片；
  3. **双马尾比例**：收窄发圈（`r_tie=0.014m`）与双马尾摆幅（收窄约 60%，自然垂落至胸腰际）。
- **复测实测证据**：
  - Blender 5.0.1 + Metal GPU 矩阵重构建与渲染：`all_passed=True`，`parts=14/14`，`uv_overlaps=0 px`（`min_gutter=33px`），`clip_violations=0`（6/6 组合 `Clip(rest/pose)=0/0`），`METAL_GPU` 渲染 `parts_review_sheet.jpg` (`2048×2112`, `19.17s`)。
  - 单元测试：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests.test_parts_library -v` → **6/6 PASSED (`OK`) in 0.011s**。
  - 已通过 `merger` 合并至 [build_parts.py](file:///Users/kael/Projects/zoetrope/parts/build_parts.py)（备份于 `parts/build_parts.bak.py`）。

### 披风×蓬蓬袖层间穿模修复与 BVH 互检补充（2026-12-11）
- **新增外衣 vs 内搭层间三角网格碰撞门禁**：在 [assemble.py](file:///Users/kael/Projects/zoetrope/parts/assemble.py) 的 `_check_frame_penetration` 中新增 `BVHTree.FromPolygons(..., all_triangles=True)` 精确三角相交检测（`bvh_outer.overlap(bvh_inner)`），同时覆盖 Rest 与 Swing 姿态下的 `outerwear_cloak <-> top_puff_sleeve / top_fitted / bottom_*`。
- **披风绕避蓬蓬袖与领口分离**：在 [build_parts.py](file:///Users/kael/Projects/zoetrope/parts/build_parts.py) 中重构 `outerwear_cloak` 为「锁骨内侧立领金扣（三维法线推开 + 横向锁定肩带内侧并转 Z 向抬升）+ 沿上臂蓬蓬袖胶囊包络后绕的背部褶皱斗篷」，使正面/3/4/背面/摆动测试中白色蓬蓬袖完整圆润无切割。
- **终轮实测证据**：
  - Blender 5.0.1 + Metal GPU 矩阵重构建与渲染：`all_passed=True`，`parts=14/14`，`uv_overlaps=0 px`（`min_gutter=33px`），`clip_violations=0`（6/6 组合皮肤穿模与层间三角重叠均为 **`0/0`**），`METAL_GPU` 渲染 `parts_review_sheet.jpg` (`2048×2112`, `17.45s`)。
  - 单元测试：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests.test_parts_library -v` → **6/6 PASSED (`OK`) in 0.013s**。
  - 正式文件已合并归位至 [build_parts.py](file:///Users/kael/Projects/zoetrope/parts/build_parts.py) 与 [assemble.py](file:///Users/kael/Projects/zoetrope/parts/assemble.py)（原文件已备份为 `.bak.py`，临时草稿已清理）。
