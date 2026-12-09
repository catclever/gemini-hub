---
id: book_card_backend_storage_and_capture_171
title: 实现读书笔记卡片后端模型、落盘解析与四维锚点联动 (book)
status: in_review
priority: high
tags:
- book
- backend
- storage
- capture
session: conversation://e366518e-150e-48a5-8655-38fbc0ac5057
---

# 实现读书笔记卡片后端模型、落盘解析与四维锚点联动 (book)

## 任务目标与背景
实现读书笔记卡片 (type: book) 后端模型与落盘管道：
1. cards.go & storage.go：新增 CardTypeBook = "book"，在 Card 结构体与 ParseCardFile YAML Frontmatter 中扩展 BookTitle (book_title) 与 BookAuthor (book_author) 字段读写，并支持 PromoteToLocal 无损保留。
2. app_capture.go & app_events.go：新增 CaptureBook(text, images, bookTitle, bookAuthor) Wails 绑定方法，支持保存附图、解析 # 标题、提取 @ 主题线引用 (threads) 与 # 标签，并将 bookTitle 与 bookAuthor 自动注入 4 维实心锚点 (object)，生成 <time>-<slug>.book.md 落盘至 Scattering/，触发 EventThoughtCaptured 与四维锚点提取。
3. book_card_test.go：编写完整单元测试覆盖 CaptureBook、Frontmatter 序列化及 ParseCardFile / LoadLocalCards 往返解析。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：PVE 节点执行 `go test -v -run TestBookCard .`（覆盖 `TestBookCard_CaptureAndLoad`、`TestBookCard_ThreadsAndKeywords` 等），全部测试 100% 通过。
- **交付追踪**：PVE `/root/Projects/Finnegan` 与本地工作区已通过 Mutagen 实时双向同步落盘（`cards.go`, `storage.go`, `app_capture.go`, `core/bus/bus.go`, `app_search_cmd.go`, `book_card_test.go`）。
