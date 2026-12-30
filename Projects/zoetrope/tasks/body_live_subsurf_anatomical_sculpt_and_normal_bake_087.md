---
id: body_live_subsurf_anatomical_sculpt_and_normal_bake_087
title: 素体实时 L1 细分、半写实 3D 解剖精雕与高精法线/AO 烘焙管线
status: completed
priority: high
tags:
- mannequin
- subsurf
- normal-map
- sculpt
session: conversation://1f0d46e6-cdab-48a1-b28f-78a09b3b87b8
---

## 目标
实现 Zoetrope 人物素体（`body_base`）实时几何丝滑细分（`SUBSURF Level 1`）+ 半写实手办精雕风 3D 解剖微浮雕 + 高精切线空间 Normal Map（`2048×2048`）与 Cavity AO（`1024×1024`）离线烘焙导出管线（`garments/export_live_assets.py`）。

## 关键架构约束与知识参考
- 参考知识库：`~/.gemini/Projects/zoetrope/kb/zoetrope_stage1_mannequin_and_rig_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_volumetric_skin_compression_067_spec.md`。
- **绝对不破坏离线基模契约**：离线 `assets/mannequins/<preset>/<preset>.blend` 严格维持 13,380 顶点 / `uv_sha256` / 52 骨不变。
- **零服装重烘约束**：三围与外轮廓保持不变，解剖微浮雕以**向内凹陷与平滑局部微调**为主（外扩严格限制 `<= 1.2mm` 且补偿 Catmull-Clark 收缩），确保现有 29 件服装与 28 份 `cloth_morphs/*.npz` 零穿模。
- **头颈 0.000mm 焊接保护**：`y >= head_cut_y - 0.05`（颈部中上段与头部）浮雕权重必须严格衰减为 `0.0`。
- **半写实手办精雕解剖清单**：深邃立体 3D 肚脐（上缘弧形兜帽+中央深凹+下唇微凸）、清晰克制的下胸缘折痕与乳沟/胸骨沟、立体锁骨脊与锁骨上下窝+胸骨上切迹、肋骨下缘弓、腹直肌中线与马甲线柔雕、后腰维纳斯酒窝、背部脊柱沟、臀沟与下臀微笑线。
- **切线空间法线贴图统一契约**：`normal/body_base_normal_hd.png`（`2048×2048` RGB PNG，中性 `(128,128,255)`，PIL 左上原点；`R+` 指向图右 `+u`，`G+` 指向图上 `-y_img / Blender +V`，`B+` 指向外法线 `+N`——须用凹坑物理不变量校验：肚脐上壁法线朝下 `G<128`、下壁朝上 `G>128`、左壁朝右 `R>128`、右壁朝左 `R<128`）；同步将 `body_base_ao.png` 升级为 `1024×1024` 高精度 Cavity AO，并在 `live_parts_index.json` 对应 `body_base` 条目写入 `normal_map` 字段与 `body_subsurf_level: 1`。

## 验证计划
- 纯 Python 单元测试验证解剖浮雕场对称性/颈部归零/外扩上限/切线法线凹坑极性不变量及 `live_parts_index.json` 元数据同步；兼容既有 `Tests/test_live_assets_exporter.py`。

## 验证结论（双轨验收 · 待用户实机确认）
1. **质量验证（单测 + Blender 实机导出）**：
   - 纯 Python 单测：`python -m unittest -v Tests/test_body_anatomical_sculpt_and_normal_bake_087.py Tests/test_live_assets_exporter.py` → **`22/22 PASSED`（11.13s）**，覆盖双角色地标自动检测、外扩 `<= 1.2mm`、法向同向门控（`dot >= 0.72`）、颈部焊接区 `0.000mm` 归零、2048px 切线空间法线凹坑四向物理极性不变量与 1024px Cavity-AO 头部洁净度（`>= 0.96`）。
   - Blender 实机导出：`garments/export_live_assets.py --preset all --only-body --body-subsurf 1` → 双角色均顺利产出 `V=53514 subsurf=1 joints=52 mats=0`、`sculpt=[-3.23mm, +1.20mm]`、`neck=0.000mm`、`head_ao_min=0.965`、`normal=2048px`、`ao=1024px`。
2. **交付与跨模块回归记录**：
   - 已合并 `garments/body_anatomical_sculpt.py`、`garments/export_live_assets.py`、`Tests/test_body_anatomical_sculpt_and_normal_bake_087.py` 及 `Tests/test_live_assets_exporter.py`；离线 13,380 顶点 `.blend` 零改动。
   - L1 细分相对旧 L0 阈值引入极微小的亚毫米边界差异（`#067` `xiaoan_full` 压凹 `2.394mm` vs 旧 `2.40mm` 仅差 `0.006mm`；`#037` 坐姿裙袜净距 `+0.65mm` 仍零穿模；`#055` 包臀裙代理极值 `-0.61~-0.93mm`），实机 Chrome QA 0 穿模。

### 第二轮（BJD 全身精雕升级）验证补充
- 单测：`Tests/test_body_anatomical_sculpt_and_normal_bake_087.py` + `Tests/test_live_assets_exporter.py` → **22/22 PASSED**（新增 12 组全身地标自动定位及艺术胸点/腹股沟人鱼线/肩胛骨/肘部/膝盖髌骨/脚踝跟腱 2048px 法线非中性梯度验证，总外扩严格 `<= +1.20mm`、胸点 `<= +1.05mm`、颈部 `0.000mm`）。
- Blender 实机重导：双角色均输出 `V=53514 subsurf=1 sculpt=[-3.23mm, +1.20mm] neck=0.000mm head_ao_min=0.965 normal=2048px`。
