---
title: Zoetrope 通用饰品体系 Phase 2 规范：多饰品叠戴、21 挂点导入与舞台微调 (#061)
description: '#061 Universal Accessory Phase 2 spec: pure-Python hat_envelope 3D dome
  conformation (with auto_extent_m growth guard), multi-accessory simultaneous stacking
  across 21 sockets, 60fps live fit-tuner with per-character PATCH persistence, Lookbook
  backward-compatible restoration, frozen window.ZoetropeAccessories API, and self-contained
  UI panels ready for #059.'
date: '2026-12-25'
---

# Zoetrope 通用饰品体系 Phase 2 规范：多饰品叠戴、21 挂点导入、`hat_envelope` 防穿模与舞台微调 (#061)

- **生效日期**：2026-12-25
- **关联任务**：`universal_accessory_multislot_and_fit_tuning_061`（承接 `#027` Phase 1 挂点底座，兼容 `#050`/`#051`/`#060`/`#062`–`#067`，便于 `#059` 整体迁移与 `#052` Colab 3D 配饰直连）
- **核心模块**：`parts/accessory_sockets.py`、`pipeline/asset_store.py`、`server.py`、`web/accessory_controller.js`、`web/asset_registry.js`、`web/asset_manager_controller.js`、`web/live_stage_controller.js`、`web/player.js`、`web/ui_bindings.js`、`web/index.html`、`web/styles.css`、`Tests/test_accessory_multislot_{backend,web}_061.py`、`Tests/visual_qa_accessories_061.py`

---

## 1. 通用帽壳防穿模入库预处理（`hat_envelope`）
1. **纯 Python/NumPy 跨角色 3D 穹顶包覆（`parts/accessory_sockets.py:apply_hat_envelope_to_glb_bytes`）**：
   - 使用与前端 `web/live_gbuffer.js:computeSocketMountMatrix` 1:1 对齐的 `compute_socket_mount_matrix_py`（Node ESM 实测最大矩阵误差 `< 1e-5`）将任意外部无蒙皮 `.glb`（支持多 Mesh/多 Primitive 及非单位节点静息变换）映射至角色静息空间；
   - 自动对 `xiaoan_full` 叠加 `state_ears_compressed` 受压态（当 `compresses_ears` 有效时）并与 `kaelina_curvy` 全头（含高马尾）联合包覆，对穿发/穿颅顶区及低帽檐束口执行平滑径向+顶部外撑并重算受推顶点法线，同时位级无损保留 `TEXCOORD_0`、`indices`、材质与内嵌纹理。
   - **防运行期回缩铁律（`updated_auto_extent_m` 联动）**：当用户上传紧身帽的初始 `auto_extent_m` 小于头围所需外径时，`apply_hat_envelope_to_glb_bytes` 随外撑比例同步放宽 `effective_auto_extent_m` 并返回 `updated_auto_extent_m`，由 `AssetStore.create_wardrobe_item` 自动同步写回 `accessory_fit.auto_extent_m`，防止运行期 `computeSocketMountMatrix` 将已外撑帽壳重新缩回穿头。
2. **后端契约扩展（`pipeline/asset_store.py` + `server.py`）**：
   - `GET /api/assets/sockets` 返回 21 项标准挂点完整中文分组标签（`label_zh`、`domain_label_zh`）；
   - `POST /api/assets/wardrobe`（JSON & Multipart）支持 `apply_hat_envelope: bool` 与 `accessory_fit.compresses_ears: bool | null`（顶层及 `fit_by_character[char]` 均支持）；
   - `POST/PATCH/GET /api/assets/lookbooks` 在快照存在 `accessory_attachments` 时校验并持久化多饰品叠戴清单，缺省时 100% 保持旧 Lookbook 无损兼容。

---

## 2. 前端同域多饰品叠戴、60fps 实时微调与侧挂冻结 API
1. **独立模块化控制器与侧挂 API（`web/accessory_controller.js` + `web/player.js`）**：
   - 严守 **`web/player.js` 46 named exports** 与 **`window.ZoetropeStage` 34 冻结方法**不变，以独立冻结全局 **`window.ZoetropeAccessories`**（11 个公开方法，对齐 `ZoetropeGravityExp`/`ZoetropeClothRestraint`/`ZoetropeSkinCompression`）暴露编程接口。
   - 内置 21 挂点静态兜底表 `STANDARD_3D_SOCKETS_FALLBACK`（零启动网络请求，仅在展开面板时按需懒刷新 `/api/assets/sockets`）。
   - 支持跨任意挂点与同域/同槽位无限量同时叠戴（`this.accessoryAttachments`），渲染层（`web/live_stage_controller.js:_resolveStackedAttachmentDraws`）使用与微调参数解耦的稳定 GLB 缓存键 `acc::<preset>::<itemId>::<socketId>::<url>`，拖动 7 个微调滑块时仅重算 `computeSocketMountMatrix`，60fps 零重复下载与零 GPU 重建；同时把已叠戴饰品纳入 `_resolveAnimeHeadEarCompressionForReel`（任意叠戴帽开启 `compresses_ears` 即可自动压折小安 3D 狐耳）。
2. **Lookbook 8 步向后兼容红线**：
   - `buildLookbookSnapshotFromState` / `validateLookbookSnapshot` / `applyLookbookSnapshot` 仅在存在 `accessory_attachments` 时序列化与恢复，保证不带该字段的旧快照严格维持 `#050` 原 10-call 8-step `callOrder`。
3. **面向 `#059` 可整块迁移的独立 UI 子树（`web/index.html` + `web/styles.css`）**：
   - 资产库服装页新增折叠卡片 `#asset-glb-accessory-upload-details`（21 挂点分组下拉 + `hat_envelope` 防穿模勾选 + 独立 `.glb` 上传并立即叠戴）与自定义卡片 `➕ 叠戴` 按钮；
   - Drawer 01 末尾新增独立可迁移子树 `#wardrobe-accessories-panel`（叠戴清单 + 7 滑块实时微调器 + `💾 保存到当前角色` 直调 `PATCH /api/assets/wardrobe/<id>` 落盘 `fit_by_character[char]`）；
   - 全量 `<input>`/`<select>`/`<textarea>` 100% `<label for>` 配对、零重复 ID、零正 `tabindex`、Pass 0 `15/16` 属性零新增、Pass 1 `8/8` 采样器零新增、零顶层 `await`。
