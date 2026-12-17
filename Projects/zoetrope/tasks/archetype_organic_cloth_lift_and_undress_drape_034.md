---
id: archetype_organic_cloth_lift_and_undress_drape_034
title: 版型驱动有机布料撩起（前侧双角翻掀+锁骨下限）与重力褪下重编（接入 Live 2.0）
status: completed
priority: high
tags:
- cloth-sim
- live-zoetrope
- garments
- archetype-driven
session: conversation://98ada367-14e8-46c9-8be2-a4eaa6df5f19
---

## 任务目标与背景
接管并全面升级服装「撩起（`hem_lift_1..5`）」与「褪下（`one_shoulder` / `half_off` / `arm_crook` / `strapless_drop` / `mid_thigh` / `knee_ankle`）」的 3D 布料物理编排（完全解耦 3D/2D 头部模块，不与 `#033` 冲突），彻底消除现有“360° 水平游泳圈 / 锁骨飞碟项圈 / 刚体整体平移 / 笔直对称硬板”的呆板观感，并接入 `#030` 级联防穿模至 `#028` Live 2.0 实时骨骼导出管线。

## 核心设计原则（零扩展负担 · 按版型原型驱动）
- 所有新布料编排按 `archetype`（`pullover_top` / `separates_bottom` / `strapless_band` / `one_piece` / `front_open_top`）与网格实时解剖基准（锁骨下沿、胸峰、腰线、胯宽、裙长 `z_min..z_max`）参数化驱动；未来每新增一件衣服只需注册 `archetype`，零额外仿真代码即可一键跑 `cloth_sim.py` + `export_live_assets.py` 直接进入实时舞台。

## 核心范围
1. **「撩起」A 方案重编（前侧双手捏角翻掀 + 锁骨下高度红线）**：
   - **下装裙类**：取消 360° 水平手风琴压环，改为前侧双角捏起向上外翻（真正形成拱门悬链线与翻折露里衬，配合 `#032` 双面里衬着色）、两侧顺胯斜垂张力褶、后摆自然垂落或仅微提，带轻微自然不对称。
   - **上衣 / 吊带 / 抹胸**：100% 最高点**严格锚定在锁骨下方 / 上胸沿**（约 `neck_z - 3.5~5.0cm`，彻底解决公主 `1.723m` 身高下高撩冲到 `1.502~1.516m` 捂脖子/下巴的问题）；采用前下摆外翻上卷贴合上胸，消灭“飞碟项圈”与硬切半圆洞。
2. **「褪下」重力松弛编排（斜挂 + 悬链垂袋 + 补齐物理覆盖）**：
   - 下装 `mid_thigh` / `knee_ankle`：改为左右一高一低斜挂（错落 `2.5–3.5cm`）+ 腰头微翻软叠褶，告别刚体平移。
   - 上衣 / 开衫 / 斗篷 `one_shoulder` / `half_off` / `arm_crook` 与抹胸 `strapless_drop`：注入前胸柔软 U/V 形悬链垂袋（Cowl Drape）、左右自然高度不对称与下胸/臂弯软布堆积；补齐 `top_fitted` & `inner_top_camisole` 的真实 Cloth 半褪仿真。
3. **接入 `#030` 级联防穿模到 `garments/export_live_assets.py`**：
   - 在 Live 2.0 导出前调用 `state_engine.apply_cascade_interlayer_shell_clamps`，保持 `ao_worn_lifted_halfoff_yrest_v2` 4 通道动态折痕 AO 与 100% UV/拓扑一致。
4. **两阶段交付**：
   - **Phase 1（标杆验证）**：先对 4 件标杆单品（`bottom_skirt_a_line`、`top_fitted`、`top_puff_sleeve`、`inner_top_tube_top`）在 `kaelina_curvy` + `xiaoan_full` 完成新版仿真、前后视觉对比图渲染与 Live 2.0 导出，交由用户直接在 `⚡ 实时骨骼 Live` 实机拍板；
   - **Phase 2（全量推广）**：手感拍板后一键铺满双体型全部 11 件物理服装并全量导出 Live 2.0 资产与全量单测回归。

## 交付验收清单
- [ ] `garments/cloth_sim.py` 按 `archetype` 重构前侧双角翻掀（锁骨下高度红线）与不对称重力褪下编排
- [ ] `garments/export_live_assets.py` 接入 `#030` 级联防穿模并保持 0-clip / UV 不变性与 4 通道动态折痕 AO
- [ ] Phase 1 标杆单品（A 字裙 + 公主马甲/泡泡袖 + 抹胸）双体型仿真 + 前后对比图 + Live 2.0 实机验收通过
- [ ] Phase 2 双体型全部 11 件物理服装铺满并完成全量回归测试

## 验证结论（Phase 1 + Phase 2 全量合入验收）
- **1. 质量验证（实证命令与结果）**：
  - 全衣橱 11 件物理服装双体型双方向（前撩 `state_hem_lift_1..5` + 后撩 `state_back_hem_lift_1..5` + 不对称垂坠褪下）Blender `CLOTH` 模拟全部通过：
    - `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python garments/cloth_sim.py --preset kaelina_curvy` -> `298.18s`, `all_uv_ok=True`, `all_zero_clip=True`（4 件裙/连衣裙 `posed_idle_zero_clip=True`，`top_fitted` 前/后撩最高点 `1.397m / 1.394m` 严格低于公主脖根 `1.467m`）；
    - `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python garments/cloth_sim.py --preset xiaoan_full --back-lift-compare-sheet` -> `423s`, `all_uv_ok=True`, `all_zero_clip=True`。
  - Live 2.0 全量 25 部件 + `body_base` 导出（集成 `#030` 级联防穿模与前后分区 `COLOR_0.g` 动态折痕 AO）：
    - `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python garments/export_live_assets.py --preset all` -> `2m37s`, exit 0（`xiaoan_full` & `kaelina_curvy` 各 25 部件 + `body_base` 写入 `assets/live_parts/live_parts_index.json`）。
  - 多视角视觉审图复核通过：`assets/parts/cloth_organic_phase1_sheet.jpg`（Front `0°` + 3/4 Side `45°`）与 `assets/parts/cloth_organic_back_lift_sheet.jpg`（Rear `180°` + Rear-3/4 `135°` + Front `0°` low check）。
  - 合并后单次全量回归验证：`.venv/bin/python -m unittest Tests/test_organic_cloth_drape_034.py Tests/test_cloth_morphs.py Tests/test_live_assets_exporter.py Tests/test_live_dual_lift_ui_034.py Tests/test_live_zoetrope_028.py Tests/test_live_zoetrope_032.py -v` -> **70/70 OK (`2.092s`, 0 failures, 0 errors, 0 skipped)**，并验证并发零冲突隔离 `#033` 3D/2D 头部模块。
- **2. 交付留痕与知识沉淀**：
  - 已合入主干文件：`garments/state_engine.py`、`garments/cloth_sim.py`、`garments/export_live_assets.py`、`web/live_gbuffer.js`、`web/player.js`、`web/index.html`、`web/styles.css`、`Tests/test_cloth_morphs.py`，新增 `Tests/test_organic_cloth_drape_034.py` 与 `Tests/test_live_dual_lift_ui_034.py`（所有 `_task_034` 草稿与 `.bak` 临时文件已清理）。
  - 知识库规范已入库：`kb/zoetrope_organic_dual_lift_cloth_and_wardrobe_sliders_spec.md`。
  - 本地预览服务 `http://127.0.0.1:18090/` 持续在线，待用户舞台实测确认后流转 `completed`。

### 补充验收：褪下三项问题修复（多方向切换 + 原版画纸锁定 + 22/22 摆臂 0 穿模）
- **1. 质量验证（实证命令与结果）**：
  - 后端增量模拟（`--preserve-lifts`，0% 改动用户已验收的前/后撩起形态）：
    - `kaelina_curvy` 全 11 件：`all_uv_ok=True`, `all_zero_clip=True`, **`all_posed_idle_zero_clip=True`**（11/11 零穿模）；
    - `xiaoan_full` 全 11 件：`all_uv_ok=True`, `all_zero_clip=True`, **`all_posed_idle_zero_clip=True`**（11/11 零穿模）；
    - 全部 22/22 服装×体型组合均补齐裙装/抹胸 `平褪 / 左斜 / 右斜` 与上衣对称 `双肩 / 左斜 / 右斜` 形态并重新导出 Live 2.0 `.glb`。
  - 前端 Live 2.0 修复：
    - Live 模式全程锁定原版 `worn` 风格画纸（彻底消除 `half_off >= 0.45` 时触发老 `#017` `state_sheet_override` 导致的裙子样式突变，保留老 2D 灯筒兼容性与 `#032` 辅助契约）；
    - GPU 防穿模碰撞体扩至 **10 椭球**（新增 `left_forearm` / `right_forearm` + 6 个四肢椭球均按骨骼段向量做 `computeSegmentAlignedLocalQuat` 轴对齐 + 臂部 `+5.0mm` 余量）；
    - Live 控制面板与右侧换装卡片均上线 `[双肩/平褪 | 左斜 | 右斜]` 三向切换（默认对称平褪/双肩）及 Pose JSON 往返序列化。
  - 合并后全量 6 套测试回归：`.venv/bin/python -m unittest Tests/test_organic_cloth_drape_034.py Tests/test_cloth_morphs.py Tests/test_live_assets_exporter.py Tests/test_live_dual_lift_ui_034.py Tests/test_live_zoetrope_028.py Tests/test_live_zoetrope_032.py -v` -> **76/76 OK (`2.279s`, 0 failures, 0 errors, 0 skipped)**。
- **2. 交付留痕**：
  - 已无损合入 `garments/cloth_sim.py`、`garments/state_engine.py`、`garments/export_live_assets.py`、`web/live_gbuffer.js`、`web/player.js`、`web/index.html`、`web/styles.css`、`Tests/test_organic_cloth_drape_034.py`、`Tests/test_live_dual_lift_ui_034.py`、`Tests/test_live_zoetrope_032.py`；严格零触碰 `#033` 3D/2D 头部模块；所有 `_task_034` 草稿与临时备份已清理。
