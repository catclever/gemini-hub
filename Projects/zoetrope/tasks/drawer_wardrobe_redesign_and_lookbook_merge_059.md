---
id: drawer_wardrobe_redesign_and_lookbook_merge_059
title: 右侧衣橱抽屉（Drawer 01）信息架构重构、视觉降噪与整套穿搭融合
status: completed
priority: medium
tags:
- ui-overhaul
- wardrobe
- lookbooks
- drawer-01
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 右侧联动工作台 × 完整衣橱一体化重构（最终定稿方案）

## 核心架构定案
1. **舞台上方单行表情条**：原动作条位置改为单行「😊 表情快捷条」（5 表情预设 + 自动眨眼 + 追鼠 + 3D/2D 头切换 + 折叠头身比微调）。
2. **舞台正下方唯一纯图标操作 Dock（无文字，悬停中文 Tooltip）**：
   - `👀` 观览旋转 / `✋` 抓手平移 | `👗` 衣物互动 / `🎬` 动作与凹造型 / `⚔️` 战损划痕 / `🖌️` 画笔涂抹 | `🔍` 特写 / `😉` 眨眼 / `↺` 复位视角；
   - 画笔/划痕条件迷你条按需浮现，凹造型后画布角落按需浮出「📸 存为姿态 + ↺ 复位」；
   - 原舞台下方冗长视角/倍速/FPS/物理条彻底归零。
3. **右侧属性面板 4 主 Tab 与下方 Dock 双向强联动**（`👗 衣物` / `🎬 动作` / `⚔️ 战损` / `🖌️ 涂鸦`）：
   - 切 `⚔️ 战损` 或 `🖌️ 涂鸦` 自动切换舞台划痕/画笔模式并同步更新鼠标光标与提示；切 `🎬 动作` 保持可旋转观览（点 `🎬/凹造型` 再进入骨骼拖拽）；切 `👗 衣物` 进入衣物交互态。
   - **👗 衣物 Tab**（砍掉 Lookbooks 前端露出、移除 Procedural 与 4 个受压快捷钮）：
     - 一级默认 **`✋ 撩起与脱衣`**：包含外衣、上衣、内搭、下装、内衣上/下、袜履全部当前在穿可互动层，已脱层收为底部穿回药丸；
     - 二级 **`🛍️ 3D 实物衣柜`**（Phase 2 落地 WebGL2 离屏 3D 实物缩略图网格，支持内置 + 自定义/AI 生衣自动出图）；
     - 二级 **`💎 3D 饰品`**（承接 `#061` 叠戴与 7 轴微调）；
     - 底部折叠 **`⚙️ 布料与物理`**（承接 XPBD 悬垂布料、防穿模 IK、皮肤暖色 3S 及高级单层表）；
     - 顶部独立工坊入口：`✨ AI 生衣`、`📤 传画纸`、`💎 传饰品`。
   - **🎬 动作 Tab**：承接 MRU 动作胶囊、暂停/倍速/FPS/Pose 导入导出、`#058` `#live-pose-inspector` 关节微调面板、全量动作库，以及 `✨ AI 图生姿态`、`📥 导入动作` 独立工坊入口。
4. **独立右侧贴边浮层工坊（不挡左侧 640×640 舞台）**：统一退休旧 `#asset-library-overlay` 3-Tab 大抽屉与顶栏多余入口。
5. **Phase 2 两大核心交互升级**：
   - WebGL2 离屏 3D 实物缩略图渲染器（每件衣服展现真实立体廓形与褶皱，含自定义/AI 生衣自动生效）；
   - 舞台 `👗` 衣物直接拖拽交互（悬停实时提示衣物层名、按住上下拖拽实时撩起/褪下、单击定位右侧滑块）。

## 验证结论
1. **质量与功能验证**：
   - **Phase 1（工作台骨架与 4 主 Tab 双向联动）**：合并后全量 11 套回归单测（`test_workbench_overhaul_059`、`test_stage_consolidation`、`test_stage_ui_slim_060`、`test_asset_manager_web_050`、`test_garment_gen_web_051`、`test_image_to_pose_web_048`、`test_interactive_pose_ui_058`、`test_accessory_multislot_web_061`、`test_unified_workbench_023`、`test_anime_head_3d_web_033`、`test_live_zoetrope_028`）**72/72 passed**（8.784s）；
   - **Phase 2（WebGL2 离屏 3D 实物缩略图 + 舞台衣物直接拖拽）**：`node --check` 5/5 通过；合并后 8 套全量回归单测（含新增 `test_07`–`test_10` 3D 框选/懒加载降级/拖拽状态机/舞台悬停拖拽单击定位回退测试）**49/49 passed**（8.293s）；
   - 全部硬红线通过：`player.js` 精确 46 exports、`window.ZoetropeStage` 精确 34 冻结方法、`window.ZoetropeAccessories` 精确 11 冻结方法、100% `<label for>`、零重复 ID、零正 `tabindex`、启动零 2D/GLB/缩略图/AI 工坊/饰品挂点预载、Pass 1 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`。
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope` 已合并落地新建 `web/garment_thumb_renderer.js` 与重构后的 `web/{index.html,styles.css,player.js,ui_bindings.js,wardrobe_controller.js,live_stage_controller.js,asset_manager_controller.js,garment_gen_controller.js,accessory_controller.js,pose_extract_controller.js,damage_controller.js}` 及 8 套同步更新/新增测试（原文件备份于 `/tmp/zoetrope_bak_059_{p1,p2}/`）；本地 `stage` 预览服务已通过 `env-manager` 重启（`http://127.0.0.1:18090/`）；架构规范已沉淀至 KB `zoetrope_workbench_dock_3d_closet_and_cloth_drag_059_spec.md`。
