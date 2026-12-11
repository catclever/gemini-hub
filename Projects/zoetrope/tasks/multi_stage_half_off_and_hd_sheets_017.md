---
id: multi_stage_half_off_and_hd_sheets_017
title: 多档位半褪形态键、状态覆盖画纸与精绘 2D 服装贴图接入
status: completed
priority: high
tags:
- paper-doll
- garment-states
- sheets
- art-pipeline
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# 多档位半褪形态键、状态覆盖画纸与精绘 2D 服装贴图接入

## 任务目标与背景
在 `#014` 单档半褪机制验证与 `#010` 图纸展平管线基础上，接入真实精绘 2D 服装画纸与多档位高表现力半褪系统（规范见 `kb/zoetrope_garment_states_and_layered_wardrobe_spec.md`）：

### 核心目标与交付
1. **真实精绘 2D 服装画纸接入与换皮验证**：
   - 替换 `#014` 验证台中的程序化纯色测试贴图，接入画师精绘或 `#010` 展平出的真实 `1024×1024` 精绘服装 `Sheet`（蕾丝、纽扣、褶皱高光、赛璐璐明暗）与 `512×512 Surface Map`，验证同廓形 0ms 换皮与涂鸦/换色表现。
2. **多档位渐进半褪 Shape Keys**：
   - 从当前二态（`worn / half_off`）扩展为多档位渐进状态（例如上衣：`worn → collar_loose（松领）→ one_shoulder（单肩滑落）→ half_off（半褪至腰）→ removed`；下装与内衣同步支持多档位微褪/掀角），结合实际参考图定标褶皱与 Silhouette，严格保持 `uv_sha256` 一致与 0 穿模。
3. **可选状态覆盖画纸（`state_sheet_override` / 翻折内衬 UV 区）**：
   - 在 `layered_reel.json` 与 WebGL2 播放器中支持按状态挂载可选的状态覆盖画纸或翻折内衬区，用于呈现半褪翻折后露出的内衬花色、特殊压褶阴影与高光细节。

起源对话：`conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b`。前置依赖：`#014`、`#010`；可与 `full_layered_wardrobe_slots_and_shells` / `#012` 协同推进。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 补充交接要点（来自 #012 正式重烘实测 · 2026-12-11）
1. **五官与前发独立精绘画纸（替代 `UVMap_Turnaround` 整图正交直投）**：
   - `#010` `fast_track` 整图矩形正交投影（`UVMap_Turnaround`）直接投到 `hm08` 与 `hair_short_bob_flick` 时，会出现：① 2D 嘴巴与 `hm08` 3D 内凹唇缝错位挤压、面部与清理后的躯干肤色不均；② 前发刘海边缘截入立绘眼睛像素。
   - 在 `#017` 接入精绘 2D 画纸时，需直接按 `hm08` `head_face_neck` 真实解剖 UV 精绘独立五官（眉眼、腮红、小嘴，统一瓷白暖肤色），以及按各部件独立 `UVMap`（左正右背）精绘发型与服装画纸——**无需重烘 `#012` 灯筒即可 0ms 替换生效**。
2. **配合 `#016` 重烘时的 `hm08` 唇沟微调**：下次随 `#016` 重烘 `body_base` 时，顺带在 Blender 中轻微平滑 `hm08` 嘴唇内凹沟并统一 `inner_mouth` 肤色，避免 3D 唇沟拉伸 2D 精绘嘴线。

## 补充验收范围（公主评审追加：皮肤细腻度与 3S 暖色阴影升级）
- **高清 2D 皮肤立绘 Sheet（2048×2048）**：将 `body_base_sheet.png` 从纯色渐变占位图升级为高精细度二次元/水彩皮肤贴图（细腻五官/眉眼睫毛/唇彩、锁骨/肩颈/胸下/膝盖/指节自然微红晕与柔和水彩肌理），零重烘热替换即可显著提升皮肤观感。
- **皮肤专属 3S 暖色阴影（Warm SSS Ramp）与防烟熏脸守卫**：在 `web/layered_player.js` 中对 `body_base` 启用暖粉/蜜桃色次表面阴影偏移与锁骨/颈窝柔和 AO，并严格规避公墓记录的“法线 Sobel 烟熏脸”与连续皮肤 Part_ID 锯齿缝问题；前端提供 `皮肤细腻/暖色3S` 开关与 `程序占位 vs 高清立绘` 实时切换对比。

## 验证结论

### 1. 质量验证（Quality Verification）
- **多档渐进半褪增量烘焙**: `.venv/bin/python garments/bake_layered_reels.py --only-layers top,bottom,outerwear` -> `229.35s` 完成 `top`（`worn` / `collar_loose` / `one_shoulder` / `half_off` / `compressed`）、`bottom`（`worn` / `hem_lifted` / `half_off`）、`outerwear`（`worn` / `draped_loose` / `half_off`）全态增量烘焙，锁定 Reverse-Z `z=[3.6717, 4.5229]`。
- **拓扑/零穿模门禁**: `assets/layered_reels/xiaoan_wardrobe_16/state_verification_report.json` (`schema_version=1.1.0`) 全部状态通过 `uv_invariant_all_passed=True`、`all_states_zero_clip=True`（含 `headwear_fox_ears` `hat_overlap_triangles=0`）。
- **高清 2D 皮肤与服装立绘 Sheet 包**: `garments/hd_sheets.py` 生成 `sheets_hd/`（`2048×2048` 纯素体 `body_base_sheet_hd.png` + `512×512` `body_base_surface_hd.png` + 15 套 `1024×1024` 高清服装/饰品立绘 Sheet + 3 套半褪翻折里衬 `state_sheet_override` 贴图），并在 `layered_reel.json` (`schema_version=2.4`) 中默认启用 `hd_illustrated`（支持与 `procedural` 实时切换对比）。
- **视觉复核与暖色 3S 着色**: 6 联对比图 `assets/layered_reels/xiaoan_wardrobe_16/hd_multistage_comparison_sheet.jpg` 视觉复核通过，上衣 4 档渐进半褪、裙摆轻撩露过膝袜蕾丝口、纯素体+暖色 3S 皮肤+蕾丝内衣近景均细腻自然、零烟熏脸、零穿模。
- **单元测试与前端检查（复用 dev 沙盒单次验证结果）**:
  - `.venv/bin/python -m unittest Tests/test_hd_multistage_task_hd_017.py Tests/test_wardrobe_layers.py Tests/test_garment_states.py -v` -> **22/22 PASS** (`0.880s`)。
  - `node --check web/layered_player.js` -> **PASS** (exit 0)。

### 2. 交付追踪（Delivery Trace）
- **合并提升（6 文件）**: `garments/state_engine.py`, `garments/hd_sheets.py`, `garments/bake_layered_reels.py`, `web/layered.html`, `web/layered_player.js`, `Tests/test_hd_multistage.py`（原文件已备份为 `.bak.*`，零 `_task_hd_017` 残留）。
- **实时预览入口**: `http://127.0.0.1:18090/layered.html`（默认开启高清立绘 Sheet 包 + 皮肤暖色 3S 阴影 + 多档渐进半褪按钮与状态里衬热切换）。
- **边界隔离**: 未触碰平行会话的 `baker/`, `contracts/`, `web/index.html`, `web/player.js`, `web/shaders.js`, `server.py`。
