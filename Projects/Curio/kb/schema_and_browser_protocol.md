---
title: Curio SQLite Schema、云端 JSON 与浏览器旁路协议
description: Curio 本地 SQLite 6 表 Schema、云端 meta.json v1 契约、WKWebView 旁路数据采集协议（含 JSONP/首屏注水）及
  config.json/Keychain 规范。
date: '2026-12-02'
---

# Curio SQLite Schema、云端 JSON 与浏览器旁路协议

## 1. SQLite 核心表规范（`GRDB.swift`）
打开连接必须执行：`PRAGMA foreign_keys = ON; PRAGMA journal_mode = WAL;`

1. **`shops`（一等公民）**
   - `id`: `TEXT PRIMARY KEY`，统一格式 `{platform}_{platform_shop_id}`（如 `1688_98213`、`taobao_44102`）。
   - `platform`: `'1688' | 'taobao' | 'tmall' | 'jd' | 'other'`。
   - 关键业务字段：`location`（产业带）、`years_open`、`repeat_rate`（0.0–1.0）、`badges_json`、`trust_tier`（`'trusted' | 'aesthetic' | 'candidate' | 'blocked' | 'unrated'`）、`alias_group_id`（同源公模/马甲厂归并）、`curator_note`。
   - 索引：`idx_shops_platform(platform)`、`idx_shops_trust_tier(trust_tier)`。
2. **`items`（单品标本）**
   - `id`: UUID v4 主键；`shop_id REFERENCES shops(id) ON DELETE SET NULL`。
   - 去重索引：`idx_items_platform_item(platform, platform_item_id)`；其他索引：`status`、`shop_id`、`created_at DESC`。
   - 内容与定价：`raw_title` / `clean_title`、`category`、`tags_json`、`specs_json`、`review_risks_json`、`selected_sku`、`unit_metric`、`unit_quantity`、`latest_price`、`latest_verified_price`、`target_price`。
   - 生命周期与状态机：`status`（`admire | compare | watch_price | bought | detoxed`）、`ai_status`（`pending | processing | done | failed`）、`sync_status`（`staging | uploading | synced | error`）、`vault_rel_path`（`items/YYYY-MM/<uuid>`）、`assets_json`。
3. **`price_records`（多轨价格历史）**
   - `item_id REFERENCES items(id) ON DELETE CASCADE`，索引 `(item_id, recorded_at DESC)`。
   - `price_type`: `'listed' | 'promo_estimated' | 'mobile_verified' | 'source_1688_anchor'`。
   - 字段：`amount`、`shipping_fee`、`min_order_qty`、`coupon_detail`、`proof_image_name`（对应 `originals/` 中核价截图文件名，如 `mobile_pay.png`）、`recorded_at`。
4. **`boards` & `item_boards`**：场景看板与多对多级联映射。
5. **`sync_queue`（纯本地状态机，不上传云端）**
   - `entity_type`: `'item_bundle' | 'item_meta' | 'shop_meta' | 'boards' | 'asset_append'`。
   - 关键控制字段：`local_payload_path`、`remote_rel_path`、`delete_local_after_sync`、`retry_count`、`next_retry_at`（索引）、`last_error`。

## 2. 云端 `meta.json` (v1) 契约要点
- `schemaVersion: 1`，包含单品全量切片：`shopId`（遵循 `{platform}_{platform_shop_id}`）、`platform`、`platformItemId`、`sourceUrl`（纯 URL）、`specs`、`reviewRisks`、`boardIds`、`assets`（`main` / `detail` / `proof`）以及 `priceHistory`。
- `priceHistory` 每条记录**必须**包含 `proofImageName`（无截图时为 `null`），确保冷重建不丢失核价截图关联。

## 3. 浏览器底座与旁路采集协议（`WKWebView`）
- **指纹与会话**：显式配置标准 macOS Safari `customUserAgent`（含 `Safari/605.1.15`）；使用固定 UUID 的 `WKWebsiteDataStore(forIdentifier:)` 保活登录态；实现 `WKUIDelegate` 处理 `target="_blank"` 与 1688 图搜新标签页。
- **旁路注入（`WKUserScript` @ `.atDocumentStart`）**：
  - 捕获 `window.fetch`、`XMLHttpRequest.prototype.send`、阿里系 `mtop` JSONP 回调以及首屏 HTML 注水状态（如 `__INIT_DATA` / `__INITIAL_STATE__`），写入内存环形缓冲，经 `window.webkit.messageHandlers.curioCapture` 按需传递给 Swift 层（零主动额外请求）。
  - 详情图提取优先读取 `data-lazyload-src` / `data-src`，过滤宽或高 `< 300px` 的装修/横幅图。

## 4. 配置文件与 Keychain 契约
- 配置文件：`~/.config/curio/config.json`，含 `storage.alistWebDAV`、`storage.localCache`（`thumbnailFormat: "jpeg"`, `thumbnailWidthPx: 400`, `thumbnailQuality: 0.78`, `maxOriginalsCacheMB: 500`）、`ai`（`provider: "openai-compatible"`, `visionModel`, `maxDetailImagesPerItem: 6`, `autoProcessOnSave`）、`browser`、`shortcuts`。
- Keychain 账户：`curio.alist.webdav`（Alist HTTP Basic Auth 密码）、`curio.llm.apikey`（VLM API Key）。
