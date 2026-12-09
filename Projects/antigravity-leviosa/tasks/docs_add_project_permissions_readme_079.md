---
id: docs_add_project_permissions_readme_079
title: 在中英文 README 补充项目级权限控制（第 17 项）功能说明与使用指南
status: completed
priority: medium
tags:
- docs
- readme
- permissions
session: 86690a80-ace4-4152-8cb5-e2484f01d735
---

# 在中英文 README 补充项目级权限控制与全量特性说明并发布

## 变更概述
1. **中英文 README 全特性同步升级**：
   - 在 `README.md` 与 `README_zh.md` 的 `## What's in the Box?` 正式加入 `🛡️ 项目级权限`（吐槽 Google 刀法金句定稿）与 `🐱 KitiGravity`；
   - 更新第 8、9、13、14、15 节，补充 `Open in -> Kitty` 伴生联动、深归档级联清理与双阶 30 天自动归档冷备、看板当前会话 Spotlight 高亮与安全 GC、会话历史中心云端冷备融合与多账号实时配额监控；
   - 补充第 17 节（项目权限恢复与守护引擎）与第 18 节（KitiGravity 伴生终端池、未安装自动隐身、划词/代码块快捷投递与安全执行）使用指南。
2. **生产环境代码与版本库全量双向一致性同步**：
   - 运行态工作区与版本库工作区所有 21 个正式 JS 模块通过 `cmp -s` 校验 100% 字节对齐。
3. **版本库发布**：
   - 提交 SHA：`37e522f`；
   - 远端推送：已推送到 GitHub `https://github.com/catclever/antigravity-leviosa.git`（`main` 分支）。

## 验证结论
1. **质量验证**：
   - 语法检查：`node --check` 针对所有核心文件均通过（Exit Code 0）；
   - 双端对比：`git status` 在 `/Users/kael/Projects/antigravity-leviosa` 输出 `nothing to commit, working tree clean`。
2. **交付追溯**：
   - Commit: `37e522f` (`feat: 恢复项目级独立权限控制与守护引擎，新增 KitiGravity 伴生终端联动及对话历史冷备管理`)；
   - Push: `e746259..37e522f  main -> main`。
