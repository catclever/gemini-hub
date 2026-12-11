---
id: full_layered_wardrobe_slots_and_shells_016
title: 扩充全量独立换装层级（内衣/袜履/帽饰/发饰/兽耳拆分）与分级径向壳层余量体系
status: completed
priority: high
tags:
- roadmap
- wardrobe
- layering
- parts
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# 扩充全量独立换装层级（内衣/袜履/帽饰/发饰/兽耳拆分）与分级径向壳层余量体系

## 任务目标与背景
衔接 #009 与 #014，为下一步 #012 正式分层纸娃娃衣柜奠定全量槽位地基（规范已沉淀至 `kb/zoetrope_garment_states_and_layered_wardrobe_spec.md`）：

### 核心目标与交付
1. **扩充 `part_spec.py` 全量独立换装层级（16+ 层逻辑槽位）**：
   - 彻底拆分原 `hair_acc` 打包层与素体内置打底，覆盖：`body_base`（纯素体皮肤，兼容 `#013` 伤痕/湿水）、`underwear_top`（文胸/抹胸）、`underwear_bottom`（内裤/安全裤）、`legwear`（丝袜/过膝袜/腿环）、`inner_top`（贴身吊带/打底背心）、`footwear`（鞋履）、`bottom`（短裤/长裤/裙装）、`top`（衬衫/泡泡袖/上衣）、`gloves_wrist`（手套/袖套/腕饰）、`outerwear`（开衫/外套/披风）、`neckwear`（颈环/领结/丝带/围巾）、`hair`（独立发型）、`tail`（独立尾饰）、`ear_acc`（独立兽耳/耳饰）、`hair_ornament`（发卡/蝴蝶结/发带/头纱）、`headwear`（帽子/王冠，可与兽耳和发饰共存）、`face_acc`（眼镜/面饰）与 `prop`（手持道具）。
2. **分级径向贴肤壳层余量与自动防穿模体系**：
   - 为贴身叠穿层制定递增径向壳层余量（如 `body +0mm → legwear +1.5mm → underwear +2.0mm → inner_top +5.5mm → bottom +8.0mm → top +12.0mm → outerwear +20.0mm`），配合 16-bit Reverse-Z 深度缓冲实现多层叠穿与部分重叠（如裙摆盖过膝袜、飘起露绝对领域）零穿模、无需对底层挖洞。
3. **首批独立贴身/袜饰/发饰资产补齐与独立分层烘焙验收**：
   - 在 `parts/build_parts.py` 中补充 `underwear_top`、`underwear_bottom`、`legwear_overknee`、`inner_top_camisole`、`hair_ornament_ribbon` 等基础廓形，并在 `garments/bake_layered_reels.py` 拆出完全独立的 `hair` / `ear_acc` / `headwear` / `tail` / `underwear` / `legwear` 灯筒验证全量混搭。

起源对话：`conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b`。前置依赖：`#009`、`#014`；下游支撑：`#012`、`#013`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **24 件模块化部件构建**: `.venv/bin/python parts/build_parts.py --part all` -> 导出全部 24 件独立 `.glb` + `_meta.json`（保留原 14 件 + 新增 10 件：文胸、底裤、过膝袜、吊带背心、玛丽珍鞋、露指手套、颈饰蝴蝶结、发饰蝴蝶结、魔女帽、圆框眼镜），`assets/parts/parts_index.json` (`part_count=24`)、`assets/parts/part_spec.json` (`wardrobe_layer_count=18`, `part_count=24`)。
- **18 层同心径向壳层零穿模验收**: `.venv/bin/python parts/assemble.py --verify-wardrobe-18 --render-review --samples 24` -> `assets/parts/wardrobe_18layer_report.json` **`all_passed=True`, `total_body_clipping_violations=0`**（`xiaoan_full_16layer_stack` 0/0、`xiaoan_skirt_socks_overlap` 0/0、`kaelina_full_16layer_stack` 0/0），生成 Metal GPU 审片图 `assets/parts/wardrobe_18layer_review_sheet.jpg`（2048×576，视觉复核通过）。
- **13 独立层衣橱 Reel 烘焙**: `.venv/bin/python garments/bake_layered_reels.py` -> 339.33s 完成 `assets/layered_reels/xiaoan_wardrobe_16/layered_reel.json`（`layer_count=13`, `pure_skin_body=True`, Reverse-Z `z=[3.6717, 4.5229]`, `uv_invariant_all_passed=True`, `all_states_zero_clip=True`），生成 4 联对比图 `assets/layered_reels/xiaoan_wardrobe_16/wardrobe_16_comparison_sheet.jpg`（视觉复核纯素体、分体内衣、半褪裙与过膝袜局部遮挡、独立发/耳/蝴蝶结/帽/尾均干净无穿模）。
- **单元测试与前端检查（复用 dev 沙盒单次验证结果）**:
  - `.venv/bin/python -m unittest Tests.test_wardrobe_layers_task_wardrobe_016 Tests.test_garment_states -v` -> **14/14 PASS** (`0.709s`)。
  - `node --check web/layered_player.js` -> **PASS** (exit 0)。
  - `Tests/test_parts_library.py` 原硬编码 `== 14` 已向后兼容调整为 `>= 14` / `issuperset` 以兼容 24 件扩展目录。

### 2. 交付追踪（Delivery Trace）
- **合并提升（7 文件）**: `parts/part_spec.py`, `parts/build_parts.py`, `parts/assemble.py`, `garments/bake_layered_reels.py`, `web/layered.html`, `web/layered_player.js`, `Tests/test_wardrobe_layers.py`（原文件已备份为 `.bak.*`，零 `_task_wardrobe_016` 残留）。
- **实时预览入口**: `http://127.0.0.1:18090/layered.html`（已切换加载 13 独立层 `xiaoan_wardrobe_16`）。
- **边界隔离**: 未触碰平行会话的 `baker/`, `contracts/`, `web/index.html`, `web/player.js`, `web/shaders.js`, `server.py`。

### 3. 评审补充：软狐耳压伏态与戴帽自动联动（`ear_acc: compressed`）
- **软耳 Shape Key 与规则引擎**: 在 `garments/state_engine.py` 新增 `headwear_fox_ears` 的 `state_compressed`（耳根固定、耳身沿帽檐下方向外向下压伏）及 `DEFAULT_LAYER_RULES` (`headwear == worn -> ear_acc: compressed`)。
- **增量单层烘焙**: `.venv/bin/python garments/bake_layered_reels.py --only-layers ear_acc` -> `38.19s` 完成 `ear_acc` 增量重烘（`uv_identical=True`, `clipping_vertex_count=0`, `hat_overlap_triangles=0`, `hat_clearance_passed=True`, `max_displacement_m=0.15898`），同步更新 `wardrobe_16_comparison_sheet.jpg`。
- **控制台与单测（复用 dev 沙盒单次验证结果）**: `web/layered.html` + `web/layered_player.js` 支持戴帽自动压伏与状态徽章提示；`Tests.test_wardrobe_layers` + `Tests.test_garment_states` **15/15 PASS** (`0.692s`)，`node --check web/layered_player.js` PASS。
