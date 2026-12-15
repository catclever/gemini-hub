---
title: Zoetrope Stage 1 参数化人体基模库与统一 52 骨标准规范 (V1.3)
description: 更新 Zoetrope Stage 1 (#008) 规范至 V1.3：精调 kaelina_curvy 体重与肌肉率（weight=0.18,
  muscle=0.42）以收窄肩宽与上臂围度（1.7229m，88.6/68.0/58.8/88.9 cm），并记录按角色默认头身比（6.5 / 7.2）与地面锚定多身高同框缩放。
date: '2026-12-15'
---

# Zoetrope Stage 1 参数化人体基模库与统一 52 骨标准规范 (V1.3)

- **生效日期**：2026-12-15
- **适用模块**：`mannequins/{rig_spec.py,body_presets.json,vrm_adapter.py,build_mannequins.py}`、`assets/mannequins/`、`Tests/test_mannequins.py`
- **下游服务对象**：`#009`（模块化部件挂点）、`#010`（图纸驱动 3D 生成）、`#011`（通用动作库重定向）、`#012`（走马灯 2D 烘焙）、`#013`（双层皮肤伤痕 UV 锚点）、`#014`（分层衣着穿脱与半褪露肤）、`#026`（公主 `kaelina` 2D 精绘头模与 640p 多层衣橱）。

---

## 1. 底层网格与 MPFB2 运行契约

- **基模来源**：开源 CC0 `MPFB2 v2.0.18`（MakeHuman `hm08` 无缝四边面人体网格 + 内置数百个解剖学形态滑块 + 官方 `mixamo` 骨架与预刷权重），已安装为 Blender 5.0 扩展 `bl_ext.user_default.mpfb`（原始包存于 `.gitignore` 忽略目录 `vendor/mpfb-v2.0.18.zip`）。
- **Blender 5.0 无头加载铁律**：
  1. 必须使用 `bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")`（必要时回退 `bpy.ops.extensions.package_install_files`），**严禁**仅调低层 `addon_utils.enable`（不会注册到 `bpy.context.preferences.addons`，触发 `ValueError: I don't seem to exist`）。
  2. 多档位批量构建时用 `_clear_scene_datablocks(bpy)` 清理场景数据块，**严禁**在档位间调用 `read_factory_settings`（会清空已注册插件偏好）。
  3. 本机 macOS 上执行 `import bpy` 需运行于 Seatbelt 沙箱外（Metal GPU 渲染与 IOKit 依赖）。

---

## 2. 统一 52 骨 Mixamo 骨架与 7 大标准挂点

- **标准骨架（52 骨）**：完全采用 MPFB2 官方 `mixamo` 骨架命名（`mixamorig:Hips` 至 `mixamorig:RightHandThumb3`，包含双手 **30 根完整指骨** 与 `mixamorig:Neck` / `mixamorig:Head`），支持 100% 零重命名导入 Mixamo `.fbx`/`.bvh` 动作，并提供双向无损 `MIXAMO_TO_VRM1` / `VRM1_TO_MIXAMO` 映射（`mannequins/vrm_adapter.py`）。
- **蒙皮约束**：全网格执行 `limit_total(4)` + `normalize_all`，实测 `0` 个未蒙皮顶点，兼容 glTF 2.0 / WebGL2 / Godot 4。
- **7 个标准部件挂点（Empty Sockets，直接父级绑定在对应骨骼下，随 `.glb` 导出）**：
  - `hair_slot` → `mixamorig:Head`
  - `headwear_slot` → `mixamorig:Head`（兼容发饰与兽耳挂载）
  - `top_slot` → `mixamorig:Spine2`
  - `bottom_slot` → `mixamorig:Hips`
  - `outerwear_slot` → `mixamorig:Spine2`
  - `prop_slot` → `mixamorig:RightHand`
  - `tail_slot` → `mixamorig:Hips`（骨盆尾椎挂点，供 `#009` 尾部饰件使用）

---

## 3. 同拓扑无缝人体契约与定标预设 (V1.3)

剥离 MPFB2 辅助壳面后，所有成人参数化档位严格保证**拓扑与连续人体 UV 100% 比特一致**：
- **顶点 / 面 / 循环数**：`13,380` 顶点、`13,378` 四边面、`53,512` loops；
- **拓扑校验码**：`face_topology_sha256 = 2ed8e59ff91b3382f114a8a2a380b66a9ced585d606f7b13e3f1e69b792bdc1b`；
- **连续人体 UV 校验码**：`uv_sha256 = 16cc1fc069f18710c12e3d0e8b75b98acf800332bbc4ca67675ba47dc0d5e835`（所有成人档位共用同一张 `1024×1024` 皮肤画纸与 `#013` 伤痕锚点零错位）；
- **上/下胸围分离测算**：`_measure_mannequin_metrics` 在纯肋骨/胸腔窗口（`torso_mask & |x| < 0.175m`）内分别扫描下胸围（`z_norm ∈ [0.660, 0.695]`）与上胸围（`z_norm ∈ [0.705, 0.745]`），直接输出 `underbust_circumference_m` 与 `bust_underbust_diff_cm`。
- **单档 `.glb` 体积**：`~914–936 KB`（含 `61` 个 glTF 节点：根/网格 + 52 骨 + 7 挂点）。
- **默认头身比与舞台同框身高缩放**：每名角色通过 `head_2d_spec.json` / `CHARACTER_EXPRESSION_PROFILES` 声明独立默认头身比（`xiaoan = 6.5`, `kaelina = 7.2`），`full_body` 模式按真实身高 `height_m` 与 `GROUND_FOOT_CELL_Y = 0.916` 地面锚定缩放，确保不同身高角色切换时不悬浮、不裁顶且直观体现身高差。

### 定标档位实测表（`mannequins/body_presets.json`）
| Preset ID | 身高 (`min_z=0`) | 上 / 下胸围 (差值) | 腰围 (横宽) | 臀围 (横宽 × 翘深) | 大腿围 / 小腿宽 | 典型设定 (`weight / muscle`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `xiaoan_full` (丰润圆臀 C-cup) | `1.6044 m` | `87.1 / 71.1 cm` (`+16.0 cm`) | `68.2 cm` (`25.0 cm`) | `99.1 cm` (`36.9 × 22.4 cm`) | `60.0 cm / 11.29 cm` | `default 6.5 头身` |
| `kaelina_curvy` (高挑清瘦紧实 V1.3) | `1.7229 m` | `88.6 / 68.0 cm` (`+20.6 cm`) | `58.8 cm` (`20.9 cm`) | `88.9 cm` (`31.5 × 20.9 cm`) | `49.9 cm / 8.96 cm` | `weight=0.18, muscle=0.42`, `7.2 头身` |

### 复现与扩展命令
```bash
# 全量重导出并生成四视图 + 关节弯折对比审查图（Metal GPU ~19s）
/Users/kael/Projects/zoetrope/.venv/bin/python /Users/kael/Projects/zoetrope/mannequins/build_mannequins.py --preset all --render-review

# 仅导出指定档位或传入自定义预设文件
/Users/kael/Projects/zoetrope/.venv/bin/python /Users/kael/Projects/zoetrope/mannequins/build_mannequins.py --preset kaelina_curvy --presets-file mannequins/body_presets.json
```
