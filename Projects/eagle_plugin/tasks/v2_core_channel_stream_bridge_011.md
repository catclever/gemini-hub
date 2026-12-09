---
id: v2_core_channel_stream_bridge_011
title: 重构 v2.0 固定频道状态机、跨站无限流混合器与无文件夹 Eagle 直存桥接
status: in_review
priority: high
tags:
- v2.0
- core
- eagle-bridge
session: conversation://8f743434-4a3d-4538-99cc-84510802c6b6
---

# 重构 v2.0 固定频道状态机、跨站无限流混合器与无文件夹 Eagle 直存桥接

## 任务目标与背景
重构核心状态管理、跨站混合无限随机流调度器与无文件夹 Eagle 直存桥接：
1. ChannelManager (src/core/channel_manager.js)：移除手动增删频道、独立密码锁与 folderId 映射；改为固定内置 4 大网站频道注册表（wallhaven, photography, anime_booru, bing），支持频道级凭证管理、子主题胶囊增删与独立【启用/临时停用】、Wallhaven 收藏夹增量同步（保留已有启停开关状态）与独立启停、已入库图片 UID 集合持久化，以及配置签名 revision 变更监听（触发随机流重刷）。
2. FeedMixer (src/core/feed_mixer.js)：跨站混合无限随机流调度器，维护全局已展示 seenUids 严格去重、站点级动态随机 seed 与游标分页、多频道并行拉取故障隔离（单站超时不阻塞其余站点出图）、世代号防竞态重置 reset() 与加权交错洗牌。
3. EagleBridge (src/core/eagle_bridge.js)：彻底移除强制创建「📻 灵感电台」文件夹树与关停即焚逻辑；实现 getSelectedFolderInfo() 读取 Eagle 当前选中目录，以及 saveWallpaperToEagle(item, options) 双参调用 eagle.item.addFromURL 将高清原图、原生标签与来源链接一键静默导入 Eagle（默认存入当前选中文件夹，未选中则入未分类）。
配套完整 node:test 单元测试。参考知识文档：kb/eagle_v1_1.md, kb/eagle_eagleplugin_v1_1_0.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (待用户实机体验确认)
- **质量与功能验证**：`npm test` 集成运行通过（`ChannelManager` / `FeedMixer` / `EagleBridge` 共 6 suites / 25 unit tests 100% PASS，全仓总计 32 suites / 93 pass / 0 fail）。已验证固定 4 频道状态持久化、子主题增删改与临时停用、Wallhaven 收藏夹增量同步保留启停状态、跨站并行故障隔离与 `seenUids` 零重复洗牌，以及无文件夹直存 Eagle 选中目录/未分类双参调用。
- **交付与产物路径**：已合入 `eagle_feed_channel/src/core/{channel_manager,feed_mixer,eagle_bridge}.js` 并打入 `eagle_feed_channel/dist/eagle_feed_channel.eagleplugin`。
