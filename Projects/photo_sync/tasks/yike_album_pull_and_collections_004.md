---
id: yike_album_pull_and_collections_004
title: 卡 B：一刻相册增量拉取、修图关联与多对多系统相册管理
status: backlog
priority: high
tags:
- feature
- yike
- ios
- schema
session: null
---

# 卡 B：一刻相册增量拉取、修图关联与多对多系统相册管理

## 任务目标与背景
卡 B：实现一刻相册增量拉取（Pull）、3 级自动修图关联（文件名编号 -> EXIF shot_at+camera_model -> 独立建档）及多对多系统相册组织管理。
已确认约束：先仅在 PhotoSync 自身 PostgreSQL 数据库中记录逻辑相册关系（Immich 尚未部署，后续可无痛对接）；用户已原则同意扩展 core_schema.rb 新增 media_collections / collection_items，具体字段设计待启动本卡时细化确认。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
