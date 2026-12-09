---
id: migrate_magician_to_workbench_001
title: 迁移 magician 三目录至 ~/workbench/magician 并校验清空原目录
status: completed
priority: high
tags:
- ops
- migration
session: conversation://d99b2b3e-b480-403e-91ae-f1848e297f3b
---

# 迁移 magician 三目录至 ~/workbench/magician 并校验清空原目录

## 任务目标与背景
将 OneDrive 下的 alchemy、goblins、golemry 三个目录完整迁移至 ~/workbench/magician/，经全文件 SHA-256 逐一校验无误后清空原 OneDrive 下的三个目录内容，并检查项目路径与依赖配置关联。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与完整性验证 (Quality & Integrity Verification)
- **预检与云端占位符水合命令**：`python3 .../scratch/migrate_magician.py --preflight`（Exit Code: `0`）——提前识别并自动拉取水合了 OneDrive 中 58 个未落盘占位文件（`alchemy` 17 个、`goblins` 6 个、`golemry` 35 个），生成全量 183 个文件的 SHA-256 清单。
- **迁移与逐文件哈希核验命令**：`python3 .../scratch/migrate_magician.py --execute`（Exit Code: `0`）——100% 通过逐文件字节数与 SHA-256 校验（`alchemy`: 74 files / 2,830,642 bytes；`goblins`: 32 files / 4,552,728 bytes；`golemry`: 77 files / 1,126,695 bytes + 3 empty dirs；总计 183 files / 8,510,065 bytes，0 mismatches），核验通过后清空原 OneDrive 三个目录内容（残留项均为 `0`）。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **新落盘目标路径**：`/Users/kael/workbench/magician/{alchemy,goblins,golemry}`
- **原目录状态**：`/Users/kael/Library/CloudStorage/OneDrive-个人/magician/{alchemy,goblins,golemry}` 三个空目录壳已保留、内部文件已全部清空。
