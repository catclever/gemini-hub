---
id: unified_closet_two_view_ui_082
title: Phase 2：衣柜前端双视图瘦身、多维筛选与 Lookbook 死代码清理
status: completed
priority: high
tags:
- wardrobe
- frontend
- ux-redesign
- cleanup
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 2：衣柜前端双视图瘦身、多维筛选与 Lookbook 死代码清理

## 任务目标与背景
承接 Phase 1（`wardrobe_xiaoan_stacking_engine`），对 Zoetrope 右侧衣柜前端进行全面瘦身与交互重构，合并「3D 衣柜」与「饰品」浏览，彻底消除三套重复控制 DOM 与前端 Lookbook 死代码：

### 核心需求
1. **右侧衣物面板收束为「身上 | 衣橱」双视图**：
   - **视图 1「身上」（Active Look）**：
     - 顶部仅保留极简「套装预设 + 4 色点」，移除冗余折叠与旧 Lookbook UI 残留。
     - 统一展示 `wornItems[]` 在身叠穿列表（服装与 3D 饰品同列，按内外顺序排列，每项带 `36×36` 3D 缩略图、区域/层级徽章、`↑`/`↓` 手动调层序按钮、`脱下` 按钮）。
     - 点击任一项（或舞台直接点选）就地展开单件微操控（服装仅露该件支持轴与左右对称按钮；3D 饰品默认仅露挂点+缩放+XYZ，精密旋转收进折叠区）。
     - **新增「最近脱下 / 最近穿搭」区**：直接绑定 Phase 1 的 `recentRemovedItems[]`，一键穿回刚脱下或最近穿过的单品。
     - 彻底删除 `#wardrobe-dynamic-axes-panel` 与 `#wardrobe-layers-list` 两套冗余控制树；底部仅留轻量的 `⚙️ 布料物理与高级`（物理开关 + 弹力滑条 + 露肤遥测）。
   - **视图 2「衣橱」（Unified Closet · 合并服装与 3D 饰品）**：
     - 彻底删除重复的 `#wardrobe-style-variants-panel`，只保留 1 份 2 列 3D 实物卡片流。
     - 极简多维筛选区：第 1 行横向「类型」多标签胶囊（全部/上装/下装/连身/内衣/袜鞋/外套/配饰/道具）；第 2 行「人物」快切（全部/小安/公主/通用）+ 搜索框 + `[筛选 ▾]` 折叠气泡（风格/场景/任务标签、来源、材质、在穿状态）+ 统一 `[＋ 添加 ▾]` 入口（AI 生衣 / 传画纸 / 传 3D 饰品）。
     - 极简卡片：单击本体默认穿戴（智能替换或脱下），角标 `[＋叠]` 强制叠穿到上一层，角标 `[⋯]` 菜单收起编辑/转正草稿/带二次确认的删除。
2. **创作工坊去套娃 & 历史死代码彻底清理**：
   - 拆除 `#wardrobe-upload-drawer`、`#accessory-import-drawer` 内多余的 `<details open>`；`#garment-gen-drawer` 拆成 `⚡ 看图生衣` / `🧊 3D 异形件` 双 Tab；21 挂点与槽位下拉改由 JS 单源生成。
   - **彻底清理前端 Lookbook 死代码（~350 行）与启动时的 `/api/assets/lookbooks` 无用请求**（舞台层不存 Lookbook，后续交由应用层）。
   - 整理 `web/styles.css` 历史覆盖层，保持 `#059`/`#073`/`#076` 二分屏极简美学与无障碍红线（100% `<label for>`、零重复 ID、零正 `tabindex`）。

### 依赖关系
- 依赖 Phase 1（`wardrobe_xiaoan_stacking_engine`）合并完成。

### 参考知识库文档
- `~/.gemini/Projects/zoetrope/kb/zoetrope_workbench_dock_3d_closet_and_cloth_drag_059_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_immersive_focus_stage_and_stroke_073_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_universal_accessory_multislot_and_fit_tuning_061_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_stage_asset_manager_050_spec.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **新增双视图专项单测 + 合并后全量回归**：
  - `uv run python -m unittest Tests/test_unified_closet_two_view_082.py Tests/test_wardrobe_stacking_engine_081.py Tests/test_asset_manager_web_050.py Tests/test_garment_gen_web_051.py Tests/test_colab_3d_web_052.py Tests/test_workbench_overhaul_059.py Tests/test_accessory_multislot_web_061.py Tests/test_focus_stage_and_stroke_073.py Tests/test_lightweight_panel_076.py Tests/test_bidirectional_linkage_077.py Tests/test_stage_consolidation.py -v`：**60/60 OK** (`11.267s`)。
  - HTML/CSS 无障碍不变量：424 唯一 ID、122 控件 `100% <label for>`、0 重复 ID、0 正 `tabindex`；前端代码净减 **-844 行**（彻底移除 `#wardrobe-dynamic-axes-panel`、`#wardrobe-layers-list`、`#wardrobe-style-variants-panel`、`#wardrobe-subtab-accessories` 与前端 Lookbook 死代码）。
  - 零启动预加载校验：启动时 0 `.webp`、0 GLB 缩略图、0 `/api/assets/sockets`、**0 `/api/assets/lookbooks`**、0 `/api/garment-gen/*`、0 `/api/pose-extract/*`。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_unified_closet_two_view_082.py`。
- 合并落盘：`web/index.html`、`web/styles.css`、`web/wardrobe_controller.js`、`web/asset_manager_controller.js`、`web/accessory_controller.js`、`web/garment_gen_controller.js`、`web/asset_registry.js`、`web/ui_bindings.js`、`web/player.js` 及 7 份配套前端契约测试（原件备份于 `/tmp/zoetrope_bak_082/`，草稿已清）。
- 状态：`in_review`（待公主实机界面验收确认后结项）。

### 3. 实机视觉修复（严格 `✓` 匹配与卡片角标防重叠 `_task_081_stackfix`）
- `web/asset_manager_controller.js`：收紧 `_findWornMatchForClosetItem` 仅按 `assetId` / `(character, variantId, !isCustom)` 严格匹配，消除跨角色兄弟款及自定义换皮误亮 `✓`；
- `web/styles.css`：将 `.closet-card .asset-card-thumb .asset-badge` 定位于左上角（`inset-inline-start: 0.34rem`），与右上角 `＋叠` 按钮彻底分离不重叠；
- 合并后全量回归：**37/37 OK** (`6.072s`)。
