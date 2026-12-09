---
title: Eagle 运行时适配与多数据源架构升级 (v1.1)
description: 修复 Eagle 运行时文件夹自动创建、重复建目录、图片导入签名异常，并增加 Bing 4K 每日精选壁纸源与 Wallhaven 全参数过滤配置
date: '2026-11-10'
---

### Eagle 运行时适配与多数据源架构升级 (v1.1)

#### 1. 核心修复与 Eagle API 运行时特性
1. **文件夹获取与树形递归检索（修复：刷新重复建目录 & 目录不自动创建）**：
   - Eagle 插件 API 中，`eagle.folder.get(options)` 必须传入查询条件（如 `id`, `isSelected`, `isRecent` 等），无参调用时会返回空数组或报错。
   - 正确获取素材库全部文件夹的方法为 `eagle.folder.getAll()`，返回带 `children` 的树状结构。
   - `EagleBridge` 实现了 `_getAllFolders()` 统一适配与 `_findFolder(folders, predicate)` 深度优先递归遍历，并在插件初始化与切换频道时执行 `autoEnsureFolders()`，彻底杜绝文件夹重复创建，并在启动时秒级就绪。

2. **壁纸导入 API 调用签名修复（修复：目录为空无法导入图片）**：
   - 官方 Plugin API 规范签名应为双参数：`await eagle.item.addFromURL(downloadUrl, { name, website, tags, folders: [folderId], folderId, annotation })`。
   - 若传入单对象 `{ url, ... }`，Eagle 底层校验器会因 URL 缺失或不是字符串抛出 `TypeError` 导致同步无果。`EagleBridge` 现已规范双参调用并提供单对象兜底降级。

3. **Bing 每日高清壁纸源（免配置、高可用）**：
   - 新增 `BingProvider`（`src/providers/bing.js`），直连微软官方 4K/UHD 高清壁纸归档与每日接口，完全免 API Key，解决网络受限或无 Key 场景。
   - 支持 4K UHD 原图与 1080p 预览图自适应分流，内置智能标题与日期标签提取。

4. **全功能源配置中心**：
   - 支持切换 Wallhaven / Bing 多数据源。
   - Wallhaven 全量参数配置：分类（General/Anime/People 三段式过滤 `111`）、纯度（SFW/Sketchy/NSFW）、画面比例（16:9/9:16/21:9/16:10）、排序策略（Random/Hot/Toplist/Latest）。
   - 设置中心新增 Wallhaven API 代理/镜像反代地址配置，解决国内用户直连 Wallhaven API 缓慢或受阻问题。

#### 2. 双轨验收测试数据
- 质量验证：35 测试套件、135 项单元测试 100% PASS（`node --test tests/**/*.test.js`）。
- 交付追溯：Git Commit `a99e0f0`，Mutagen `eagle-plugin` 双端实时同步对齐。
