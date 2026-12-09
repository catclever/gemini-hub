---
id: baker_stylized_6h_uv_reel_006
title: 实现 6.5 头身素体 16 帧 UV 灯筒烘焙器与双套初始画纸生成管线
status: completed
priority: high
tags:
- mvp
- baker
- bpy
- uv-reel
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# 实现 6.5 头身素体 16 帧 UV 灯筒烘焙器与双套初始画纸生成管线

## 任务目标与背景
Phase 1 MVP 拆分任务 A：基于本机 `.venv`（`bpy 5.0.1` Metal GPU + `numpy` + `pillow`）实现 6.5 头身少女/少年素体（`preset_stylized_6h`）离线 UV 灯筒烘焙器与双套初始画纸生成管线。

### 核心技术契约（参见 `kb/zoetrope_uv_reel_architecture_and_mvp.md`）
1. `baker/uv_encoding.py`：12-bit 无损 RGBA8 UV 打包/解包（`R=u_hi`, `G=v_hi`, `B=(u_lo<<4)|v_lo`, `A=coverage`），`uv_origin="top-left"`；前景边缘 `2px` 形态学外扩避免半透明轮廓踩空；无损 WebP 读写。
2. `baker/bake_6h_reel.py`：Blender `bpy 5.0.1` 程序化构建 6.5 头身素体（头、发丝、躯干、四肢、腰带蝴蝶结、带 Blender `CLOTH` 物理摆动的 A 字百褶裙），周期性待机歪头+轻摆手+微风摆裙 16 帧闭环烘焙。采用 Cycles `Raw` 线性色彩管理 + `OPEN_EXR` float32 1-spp UV/PartID Pass + 16-spp AO/Camera-Normal/Alpha Pass，严禁 RGB 混叠腐蚀位打包通道；输出 `assets/reels/stylized_6h_idle_breeze/{reel_uv.webp, reel_aux.webp, reel.json, baker_contact_sheet.jpg}`（`1760×1760`，`4×4`×`440px`）。
3. `baker/sheet_generator.py`：按同一套非重叠 UV 岛布局（岛周留足 bleed 边距）生成 `1024×1024` 静态画纸 `cotton_meadow`（棉麻水彩裙）与 `silk_cinnabar`（朱砂暗纹丝绸裙+薄纱+微光挂饰）、半分辨率 `512×512` 无损 Surface Map（`R=Material_ID`, `G=Color_Slot`, `B=Ink_Protect`, `A=Soul_Glow`）及裁剪线参考图 `uv_guide.png`。
4. `Tests/test_uv_baker.py`：验证 12-bit 编解码精度、无损往返、16 帧闭环连续性、布料运动幅度及 Part_ID 完整性。

父任务：`zoetrope_mvp_uv_reel_prototype_002`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest discover -s Tests -p "test_*.py" -v` 合并后执行通过（`Ran 7 tests in 8.565s — OK`）；Blender 5.0.1 Metal GPU 离线烘焙实测耗时 `158.0s`（16 帧 440×440），`loop_closure_uv_mae=0.000946`、`loop_closure_alpha_mae=0.001269`、`skirt_max_vertex_displacement_m=0.03294m`，`Part_ID 1..6` 覆盖完整，已肉眼验收 [baker_contact_sheet.jpg](file:///Users/kael/Projects/zoetrope/assets/reels/stylized_6h_idle_breeze/baker_contact_sheet.jpg) 与两套画纸。
- 交付与环境流向：已合并正式代码 `baker/{__init__.py,uv_encoding.py,sheet_generator.py,bake_6h_reel.py}`、`Tests/test_uv_baker.py`，及烘焙资产 `assets/reels/stylized_6h_idle_breeze/*`、`assets/sheets/*`。
