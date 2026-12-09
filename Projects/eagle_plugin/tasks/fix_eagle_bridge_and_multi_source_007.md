---
id: fix_eagle_bridge_and_multi_source_007
title: 修复 Eagle 运行时兼容性与全功能多源配置中心
status: completed
priority: medium
tags: []
session: null
---

# 修复 Eagle 运行时兼容性与全功能多源配置中心

## 任务目标与背景
修复真实 Eagle 运行时的核心兼容性问题：1. 自动创建并定位根目录与频道目录；2. 修复 eagle.folder.getAll() 树状递归检索防止刷新重复建目录；3. 修复 eagle.item.addFromURL(url, options) 双参数签名及 folders 数组参数确保图片成功入库；4. 开放完整多数据源配置能力（新增 Bing 每日高清壁纸源，开放 Wallhaven 分类/纯度/比例/排序等高级源配置）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

# [fix_eagle_bridge_and_multi_source_007] 修复 Eagle 运行时兼容性与全功能多源配置中心

## 任务目标
解决用户在真实 Eagle 4.0+ 桌面客户端测试时反馈的 4 项严重问题：
1. 文件夹不会被自动创建；
2. 每次刷新会新增一个文件夹（重复建文件夹）；
3. 文件夹是空的，没有图片（调用签名不匹配导致下载未写入）；
4. 缺少源的配置能力（缺乏 Wallhaven 详细过滤维度，以及缺乏免配置的备选官方源如 Bing 每日高清壁纸）。

## 核心实现
1. **EagleBridge 树形递归与官方 API 修正**：
   - 适配 `eagle.folder.getAll()` 获取层级目录树并实现深度递归查找 `_findFolder`，修复了 `eagle.folder.get()` 无参返回空导致重复建目录的问题。
   - 增加前端自启动 `autoEnsureFolders()` 与频道切换时自动建目录机制，确保启动或建频时目录即时就绪。
   - 修复 `eagle.item.addFromURL(downloadUrl, { name, website, tags, folders: [folderId], folderId, annotation })` 双参官方签名并保留单对象兼容降级。
2. **新增 Bing 4K 每日精选壁纸源 (`BingProvider`)**：
   - 免 API Key、零配置开箱即用，高可用访问微软官方 4K/UHD 高清壁纸日更归档。
   - 原图与预览图自适应解析，内置智能标题与分类标签。
3. **全功能配置中心**：
   - 支持数据源切换（Wallhaven / Bing）。
   - Wallhaven 分类过滤（通用/动漫/人物）、内容纯度（SFW/Sketchy/NSFW）、比例选择（16:9/9:16/21:9/16:10）、排序策略（Random/Hot/Toplist/Latest）。
   - 设置中心新增 Wallhaven API 代理/镜像反代地址配置。

## 验证结论（双轨验收）
1. **质量验证 (Quality Verification)**：
   - 执行命令：`cd eagle_feed_channel && npm test`
   - 测试结果：35 测试套件、135 项单元测试 100% 全部通过（耗时约 120ms，零外部依赖）。
   - PVE 远端验证：`ssh Antigravity "cd /root/Projects/eagle_plugin/eagle_feed_channel && npm test"`，35 套件 135 测试 100% PASS。
2. **交付追溯 (Delivery Trace)**：
   - Git Commit SHA: `a99e0f0`
   - Mutagen 会话：`eagle-plugin`（双向同步 8 个目录 20 个文件，状态 `Watching for changes` 无延迟对齐）。
