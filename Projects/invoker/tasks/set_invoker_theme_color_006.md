---
id: set_invoker_theme_color_006
title: 为 invoker / magician 配置专属主题色（#5B2E6B 秘法紫晶）
status: completed
priority: low
tags:
- theme
- config
session: conversation://d99b2b3e-b480-403e-91ae-f1848e297f3b
---

# 为 invoker / magician 配置专属主题色（#5B2E6B 秘法紫晶）

## 变更概述
扫描全局 22 个已有项目配色以避免撞色，为 invoker / magician 选定高辨识度主题色「秘法紫晶 Arcane Amethyst (#5B2E6B)」，同步写入仓库与集中元数据 .vscode/settings.json、IRON_RULES.md 并提交 Git。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论

### 1. 配色查重与配置核验 (Quality & Verification)
- **执行命令**：`python3 .../scratch/set_invoker_theme.py`（Exit Code: `0`）
- **全局撞色审计**：扫描现有 `22` 个项目（`29` 份 `settings.json`）配色，在候选秘法/炼金色系中以最大视觉距离（Redmean 距离 `61.6`，最近项目为 `ai-spss` `#4E3F4E`）自动选定 **`#5B2E6B`（秘法紫晶 / Arcane Amethyst）**，搭配高对比度前景色 `#F3EDF7` 与边框提亮 `#D8B4FE`。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **Git 提交**：`/Users/kael/workbench/magician` `main` 分支 `96df678`（`chore: set project theme color #5B2E6B`，已放行 `!.vscode/settings.json`）
- **双轨落盘**：
  - `/Users/kael/workbench/magician/.vscode/settings.json`
  - `/Users/kael/.gemini/Projects/invoker/.vscode/settings.json`（供本地 TaiChi 主题同步）
  - `/Users/kael/.gemini/Projects/invoker/IRON_RULES.md`（已追加 `Theme-Color: #5B2E6B`）
