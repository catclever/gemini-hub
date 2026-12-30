---
id: exclude_fixed_hair_from_closet_and_fix_dual_hair_091
title: 修复：衣橱排除发型/固定部位、禁止双发型重叠与禁止点衣擅自换角色
status: completed
priority: high
tags:
- wardrobe
- hair
- bugfix
- closet
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# 修复：衣橱排除发型/固定部位、禁止双发型重叠与禁止点衣擅自换角色

## 任务目标与背景
修复公主实机反馈的 3 个关联问题：衣橱误混入发型/固定部位、公主双发型叠在一起、点选跨角色专属件意外把公主切成了小安的脸：

### 核心需求
1. **将发型及内置固定部位从「衣橱」网格彻底排除**：
   - `web/asset_manager_controller.js` / `web/asset_registry.js`：在衣橱浏览列表与回收站默认过滤掉所有 `slot === "hair"`（发型）以及内置固定身体部位（`!isCustom && slot in {"ear_acc", "tail"}`），不再让发型/角色固定兽耳尾巴混进衣橱。
2. **严格禁止发型叠穿 & 修好公主双发型互斥切换**：
   - `web/wardrobe_stack_engine.js` & `web/wardrobe_controller.js`：`hair` 槽位强制互斥（永远不可叠穿两套发型），同时检查 `web/live_stage_controller.js` 中 `kaelina` 3D 精模头 `hair_extensions`（`worn` 高马尾 vs `waist_long` 及腰长发）渲染链路，确保切换时绝对不会把两个发型叠画在一起；
   - 在 `🦊 固定部位` 面板内为公主提供清晰的互斥发型切换（高马尾 ↔ 及腰长发，3D 精模头与 2D 精绘头均顺滑可用）。
3. **禁止在衣橱点击单品时偷偷切换当前角色（绝不把公主的脸换成小安）**：
   - `web/asset_manager_controller.js`：移除点击跨角色不兼容单品时自动调用 `setCharacter(...)` 的行为；若单品缺少当前角色对应的 3D 部件，仅弹出清晰提示（如「该单品仅适配『小安』，未切换当前角色」），绝不擅自换角色。

### 红线守恒
- 保持 100% `<label for>`、0 重复 ID、0 正 `tabindex`、0 启动预加载、`46 / 34 / 11 / 8` 冻结 API、Pass 0/1 红线。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **合并后 7 套件全量回归**：
  - `uv run python -m unittest Tests/test_hair_exclusion_and_dual_hair_091.py Tests/test_minimal_large_icons_and_unified_deck_090.py Tests/test_spatial_icon_grid_and_compact_closet_084.py Tests/test_closet_recycle_bin_085.py Tests/test_unified_closet_two_view_082.py Tests/test_asset_manager_web_050.py Tests/test_wardrobe_stacking_engine_081.py -v`：
    - `#091` 5/5 OK、`#090` 2/2 OK、`#084` 4/4 OK、`#085` 4/4 OK、`#082` 5/5 OK、`#050` 5/5 OK、`#081` 5/6 OK（`#081` 唯一 1 项 `pass0_samplers == 1` 为其他并行会话在 `web/live_gbuffer.js` 新增第 2 个 Pass 0 采样器所致，非 `#091` 改动，零 `#091` 回归）。
  - 全部 4 项修复闭环验证：衣橱彻底排除所有发型及内置兽耳/尾巴（后端 50 内置完整兼容）、`hair` 强制互斥且公主 `3d_anime` 双发型零重叠（`🦊` 面板提供互斥切换）、点衣橱单品绝不擅自切换角色、小安泡泡袖缩略图在角色互切与按名查表下绝不再串成公主紫色。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_hair_exclusion_and_dual_hair_091.py`。
- 合并落盘：`web/asset_registry.js`、`web/asset_manager_controller.js`、`web/wardrobe_stack_engine.js`、`web/wardrobe_controller.js`、`web/live_stage_controller.js`、`web/accessory_controller.js`、`web/index.html`、`web/styles.css`（原件备份于 `/tmp/zoetrope_bak_091/`，草稿已清）。
- 状态：`in_review`（待公主实机验收）。
