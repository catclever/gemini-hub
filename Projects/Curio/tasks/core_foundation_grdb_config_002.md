---
id: core_foundation_grdb_config_002
title: 'Task 1: 搭建 Curio SwiftPM 工程底座与 GRDB 数据层'
status: completed
priority: high
tags:
- phase1
- foundation
- sqlite
- grdb
session: conversation://01ac71a0-1a29-45c6-be43-0e7725eea3e4
---

# Task 1: 搭建 Curio SwiftPM 工程底座与 GRDB 数据层

## 变更概述
- 初始化 `Package.swift`（Swift 6.0, `.macOS(.v14)`），集成 `GRDB.swift`（`7.12.1`），划分 `CurioCore`、`CurioApp`（含极简占位入口）与 `CurioCoreTests` 三个 target。
- 实现 `CurioPaths`（严格隔离 `Application Support/dev.local.curio/` 持久化目录与 `Caches/dev.local.curio/` 可重建热缓存）、`CurioConfigStore`（对齐 `config.json` 完整字段与默认回退）与 `KeychainStore`（Security framework + 测试用 `InMemorySecretStore`）。
- 实现 `DomainModels`（全部 7 个领域枚举、6 张表 GRDB Record、`{platform}_{platform_shop_id}` 规范 ID 与 `items/YYYY-MM/<uuid>` 路径构造）与 `CloudVaultModels`（`meta.json` v1 契约，含 `proofImageName` 可空保留与双向映射）。
- 实现 `DatabaseManager`（`DatabasePool` + `PRAGMA foreign_keys = ON` + `PRAGMA journal_mode = WAL` + 6 表迁移与索引）与 `CurioRepository`（店铺/单品/价格/看板/防重/筛选/解毒统计/`sync_queue`/冷重建辅助方法）。

## 验证结论
- **质量与功能验证**：
  - 沙盒内执行 `TMPDIR=/Users/kael/Projects/Curio/.build/tmp CLANG_MODULE_CACHE_PATH=/Users/kael/Projects/Curio/.build/clang-cache SWIFTPM_MODULECACHE_OVERRIDE=/Users/kael/Projects/Curio/.build/swift-cache swift test --disable-sandbox --cache-path /Users/kael/Projects/Curio/.build/spm-cache --config-path /Users/kael/Projects/Curio/.build/spm-config --security-path /Users/kael/Projects/Curio/.build/spm-security -Xswiftc -module-cache-path -Xswiftc /Users/kael/Projects/Curio/.build/swift-cache -Xcc -fmodules-cache-path=/Users/kael/Projects/Curio/.build/clang-cache -Xswiftc -plugin-path -Xswiftc /Library/Developer/CommandLineTools/usr/lib/swift/host/plugins/testing`。
  - 编译：`Build complete! (14.16秒)`，退出码 `0`，零错误零警告。
  - 单测：`Test run with 9 tests in 1 suite passed after 0.040 seconds.`（9/9 通过，覆盖路径分层、Config 读写、Keychain 内存替身、WAL 与外键约束、CloudItemMeta v1 与冷重建、解毒金额统计、防重筛选与 sync_queue 调度）。
- **交付与环境流向**：
  - 本地依赖已解析并写入 `Package.resolved`（`GRDB.swift@7.12.1`），源码落盘于 `/Users/kael/Projects/Curio/{Package.swift,Sources/,Tests/}`。
