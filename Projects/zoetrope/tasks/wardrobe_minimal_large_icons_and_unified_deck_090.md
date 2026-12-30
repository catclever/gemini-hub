---
id: wardrobe_minimal_large_icons_and_unified_deck_090
title: Phase 7：身上去行标签、放大 64px 图标与固定部位/物理纯图标并入底部互斥区
status: completed
priority: high
tags:
- wardrobe
- ui-polish
- minimalism
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 7：身上去行标签、放大 64px 图标与固定部位/物理纯图标并入底部互斥区

## 任务目标与背景
按公主的极简视觉微调反馈，进一步精简「身上」面板布局并统一底部互斥面板区：

### 核心需求
1. **去掉每一行左侧的「头/颈 / 上身 / 下身·上 / 下身·下」文字标签**：保留 4 行解剖分区结构与 `aria-label` 无障碍语义，视觉上直接列出各行图标（用轻盈行距与细微分隔线区分），释放左侧宽度。
2. **放大在穿方形图标**：将 `.worn-zone-tile` 从 `52×52` 放大至 **`64×64`**（桌面窄栏自适应流畅排布），让 3D 衣物缩略图一眼可辨。
3. **固定部位与布料物理收口为 2 个纯图标按钮，并共享底部互斥操作区（可被衣物操作栏覆盖）**：
   - 将原独立的折叠 `<details>`（固定部位栏与布料物理栏）改为底部面板区顶栏右侧的 2 个纯图标切换按钮（`🦊` 固定部位 + `⚙️` 布料物理，配 `title`、`aria-label`、`aria-pressed`）；
   - 底部 `#wardrobe-bottom-deck` 成为唯一的互斥内容区（4 态互斥）：
     - 默认无选中：`最近脱下`（`#wardrobe-recent-tray`）
     - 点击 `🦊`：展开固定部位（头发 / 兽耳 / 尾巴纯点击穿脱大图标）
     - 点击 `⚙️`：展开布料物理与高级（5 物理开关 + 弹力滑条 + 露肤遥测）
     - 单击任意衣物图标或点击/拖拽舞台衣物：立即以该单件衣物操作栏**覆盖**当前底部区（点 `✕` 或再点该衣物图标关闭后回到默认 `最近脱下`）。

### 红线守恒
- 保持 100% `<label for>`、0 重复 ID、0 正 `tabindex`、0 启动预加载、`46 / 34 / 11 / 8` 冻结 API、无忽略容量开关。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **合并后 7 套件全量回归（35/35 OK）**：
  - `uv run python -m unittest Tests/test_minimal_large_icons_and_unified_deck_090.py Tests/test_spatial_icon_grid_and_compact_closet_084.py Tests/test_unified_closet_two_view_082.py Tests/test_lightweight_panel_076.py Tests/test_workbench_overhaul_059.py Tests/test_closet_recycle_bin_085.py Tests/test_stacking_morph_decouple_and_depth_086.py -v`：**35/35 OK**（`10.543s`，0 失败，0 错误）。
  - 全部 4 项精修落地验证通过：去掉 `.worn-zone-label` 左侧行文字、在穿方块放大至 `64×64`、固定部位 `🦊` 与布料物理 `⚙️` 纯图标按钮并入 `#wardrobe-bottom-deck` 4 态互斥区（可被衣物操作栏直接覆盖，`Esc` / `✕` 归回 `最近脱下`）、衣橱 5 列紧凑小图 + 原生 `280px` 渲染的 `260×260` 悬浮大图预览。
  - 红线全守：100% `<label for>`、0 重复 ID、0 正 `tabindex`、0 启动预加载、`player.js` 46 exports / `ZoetropeStage` 34 / `ZoetropeAccessories` 11 / `ZoetropeWardrobe` 8。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_minimal_large_icons_and_unified_deck_090.py`。
- 合并落盘：`web/index.html`、`web/wardrobe_controller.js`、`web/player.js`、`web/ui_bindings.js`、`web/asset_manager_controller.js`、`web/garment_thumb_renderer.js`、`web/styles.css` 及 4 份配套契约测试（原件备份于 `/tmp/zoetrope_bak_090/`，草稿已清）。
- 状态：`in_review`（与 `#081`–`#086` 一并待公主实机终验）。
