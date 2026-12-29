---
id: closet_batch_manage_and_recycle_bin_085
title: Phase 5：衣橱批量管理模式与底部折叠回收站（多选恢复 / 彻底删除）
status: in_review
priority: high
tags:
- wardrobe
- closet
- recycle-bin
- batch-manage
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 5：衣橱批量管理模式与底部折叠回收站（多选恢复 / 彻底删除）

## 任务目标与背景
在「衣橱」视图中新增批量管理模式与底部默认折叠的「回收站」栏，支持将不用的服装/饰品资产软隐藏至回收站、在回收站内多选恢复或彻底删除：

### 核心需求
1. **后端叠加层回收站支持（严守 `#050` 内置只读红线）**：
   - `pipeline/asset_store.py` + `server.py`：
     - 自定义单品支持 `hidden` / `trashed` 软删与恢复（复用既有 `PATCH /api/assets/wardrobe/<id>` 的 `hidden: true/false`）及 `DELETE /api/assets/wardrobe/<id>` 物理彻底删除；
     - 内置单品在 `assets/custom_assets/wardrobe/registry.json` 中维护 `hidden_builtin_ids` 叠加层（**严禁修改或删除磁盘上的内置文件**），支持经新轻量接口或 `POST /api/assets/wardrobe/trash` / `restore` / `purge`（批量操作接口，向后兼容既有单件 CRUD）将内置单品同样移入回收站（从主衣橱隐藏）与一键恢复；对内置单品发起彻底删除时保护内置文件不被删除并给出明确返回计数（`deleted_custom_ids` + `skipped_builtin_ids`）。
2. **「衣橱」批量管理模式**：
   - 在衣橱工具行新增 `[管理]` 按钮；开启后进入批量多选模式（显示紧凑批量条：`已选 N 件`、`[全选当前]`、`[移入回收站]`、`[取消]`）；
   - 管理模式下点击小图标切换多选态（不触发穿脱）；移入回收站时自动卸下身上正在穿的对应单品；
   - 普通模式下自定义单品的 `[⋯]` 菜单也提供「移入回收站」入口。
3. **「衣橱」最底部默认折叠「回收站」栏 (`#closet-recycle-bin-details`)**：
   - 位于衣橱网格最下方，默认收起（`▸ 回收站 (N)`），点击才展开；
   - 内部小图标直接**点击多选**（同样支持悬浮看大图预览）；
   - 提供 `[全选]`、`[恢复]`（批量恢复回主衣橱）与 `[彻底删除]`（二次确认防误删，永久删除自定义资产文件；若选中含内置件则清晰提示内置件不可彻底删除）。

### 依赖关系
- 依赖 `#084`（`wardrobe_spatial_icon_grid_and_compact_closet_084`）合并完成后立即启动。

### 红线守恒
- 严守 `#050` 内置资产只读与 `403` 守卫、零启动预加载、`100% <label for>`、0 重复 ID、0 正 `tabindex`、`46 / 34 / 11 / 8` 冻结 API。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **合并后 6 套件全量回归（28/28 OK）**：
  - `uv run python -m unittest Tests/test_closet_recycle_bin_085.py Tests/test_spatial_icon_grid_and_compact_closet_084.py Tests/test_unified_closet_two_view_082.py Tests/test_glb_cavity_and_tightness_083.py Tests/test_asset_manager_web_050.py Tests/test_wardrobe_stacking_engine_081.py -v`：**28/28 OK**（`15.446s`，0 失败，0 错误）。
  - 覆盖验证：后端 `POST /api/assets/wardrobe/recycle-bin`（`trash` / `restore` / `purge`）与 `hidden_builtin_ids` 叠加层持久化、`#050` 内置资产只读与 `403` 守卫、前端 `[管理]` 批量多选移入回收站（在穿项自动脱下不留幽灵）、底部默认折叠 `#closet-recycle-bin-details` 直接点击多选 + 悬浮大图预览 + `[恢复]` + 4s 二次确认 `[彻底删除]`、全红线守恒（100% `<label for>`、0 重复 ID、0 正 `tabindex`、0 启动预加载、`46 / 34 / 11 / 8` 冻结 API）。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_closet_recycle_bin_085.py`。
- 合并落盘：`pipeline/asset_store.py`、`server.py`、`web/index.html`、`web/asset_manager_controller.js`、`web/styles.css`（原件备份于 `/tmp/zoetrope_bak_085/`，草稿已清）。
- 状态：`in_review`（与 `#081`–`#084` 一并交由公主实机验收）。
