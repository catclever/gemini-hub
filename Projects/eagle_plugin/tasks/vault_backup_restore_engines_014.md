---
id: vault_backup_restore_engines_014
title: 实现本地增量扫描、断点备份调度、防误删快照与一键还原引擎
status: in_review
priority: high
tags:
- eagle_cloud_vault
- backup-engine
- restore-engine
session: conversation://3a75cd15-06ba-4205-98c0-c63bf9a33ee9
---

# 实现本地增量扫描、断点备份调度、防误删快照与一键还原引擎

## 任务目标与背景
实现 `eagle_cloud_vault` 核心备份与还原引擎：LibraryScanner（基于 mtime.json 与本地账本零 PROPFIND 差量扫描、跳过缩略图开关、孤儿文件识别）、BackupEngine（断点续传持久化队列、原子提交根目录元数据、_vault_snapshots 历史快照、防误删保留与显式孤儿清理、后台定时调度）与 RestoreEngine（云端库/历史快照探测、限流断点续下还原），并完成端到端真实磁盘+内存 WebDAV 单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证：`dev` 子代理通过零拷贝 ESM `registerHooks` 沙箱执行 `engines.test.js` -> **2 suites, 10 passed, 0 failed**（耗时 209ms），完整覆盖首次全量备份原子顺序、0-PROPFIND 增量备份、`skipThumbnails` 防误判孤儿、重启断点续传、Alist/115 `405` 熔断暂停与恢复、Append-Only 孤儿扫描与显式清理、T1/T2 历史快照还原与断点续下，以及后台定时调度器。
- 交付产物：已合并落盘至 `eagle_cloud_vault/src/core/{library_scanner,backup_engine,restore_engine}.js` 及 `eagle_cloud_vault/tests/engines.test.js`。
