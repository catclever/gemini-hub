---
id: yusi_backend_projection_and_reconcile_228
title: 实现「语丝」(line) 后端 1:N 虚拟投影、对账引擎与独立脱敏关键词提取
status: in_review
priority: medium
tags:
- yusi
- phase1
- backend
- virtual-card
session: conversation://e86df2fd-e7e9-4b33-a667-141ea918422f
---

# 实现「语丝」(line) 后端 1:N 虚拟投影、对账引擎与独立脱敏关键词提取

## 任务目标与背景
实现「语丝」(CardTypeLine / type: line) 一期后端核心能力（设计文档：design/2026-12-14_yusi_virtual_line_card_design.md）：
1. cards.go 新增 CardTypeLine ("line") 与 ExcerptMeta 契约（id, text, keywords, used_in）。
2. storage.go 实现 1:N ParseCardBundle（1 张母卡 + 0..N 张 Meta.isVirtual=true、Meta.sourceCardId 的一等公民虚拟语丝卡），LoadLocalCards 平铺并列注入检索与舞台池。
3. 实现正文 ==...== 与 frontmatter excerpts: 三步对账逻辑（精确匹配 -> 相似度认领继承原 id/tags/used_in -> 新增 ULID），采用无损 yaml.Node 写回与防环监听保护；外部纯手写 ==...== 缺省 frontmatter 时生成确定性兜底 ID。
4. 独立 4 维关键词引擎仅喂入该单句文本（严禁携带母日记上下文，确保公私脱敏），支持 `:line ` 独立诗签卡录入、core/search 全文检索、@ 线索引用、/bugu 参数选择及 app_events.go 文件变更增量同步。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 质量与功能验证 (PVE dev 子代理实测)
- 实施：`cards.go` (`CardTypeLine`, `ExcerptEntry`)、`core/line/` (`extract.go`, `reconcile.go`, `frontmatter.go`)、`storage.go` (`ParseCardBundle` 1:N 虚拟投影与隐私隔离)、`core/keywords/`（单句脱敏 4 维关键词提纯）、`app_capture.go` (`CaptureLine`)、`app_events.go` (`onFileModified` -> `line:bundle_synced`)、`app_search_cmd.go` (`SearchLocalCards` 防 `seenContent` 碰撞)。
- 验证：`go test -count=1 ./...` 26/26 测试包全部通过（0 失败；含 `core/line` 5/5、`core/keywords` 24/24、根目录 Yusi 套件 4/4）。
