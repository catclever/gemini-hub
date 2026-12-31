---
id: readme_restructure_and_play_manual_028
title: 按产品经理批注重构双语 README 并拆分 Play Manual 与源码构建文档
status: completed
priority: high
tags:
- documentation
- readme
- polish
session: conversation://c75f1e0a-002d-45de-99a5-1c165babf1e2
---

# 按产品经理批注重构双语 README 并拆分 Play Manual 与源码构建文档

## 任务目标与背景
Restructure README.zh-CN.md and README.md based on user annotations: concise Why Glint, Typical Scenarios (recommending Velja), Features, Installation, Core Controls (clarifying Mode B config dependency), pure Project Structure tree; extract full Play Manual (MANUAL.zh-CN.md / MANUAL.md) and developer build/tokens guide (BUILDING.md). Pending user review before git push.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **信息架构重构与多轮 PM 批注收敛**：完成中英文双语主文档（`README.zh-CN.md` / `README.md`）精简重排，结构收敛为「为什么要有 Glint → 典型场景（用户亲自执笔中英同步，含 Velja 反向增强与 Zen Browser 自动识别）→ 核心特性（9 条独立特性）→ 安装与上手 → 核心操作说明（3 列精简表 + Mode B 强依赖配置提示）→ 纯工程结构树 → 姊妹生态（Qled）→ 开源协议（MIT-NC）」。
- **文档分层拆解**：独立拆出双语 Play Manual（`MANUAL.zh-CN.md` / `MANUAL.md`，涵盖全量快捷键、需配合 Velja 的全局 `Fn + 点击`、Bitwarden `rbw`、`config.json` 全字段参考与 `glint://` CLI）以及开发者构建文档（`BUILDING.md`，涵盖源码编译、本地证书、单元测试、Release 打包与 Design Tokens）。
- **笔误校对**：按用户指定修正 `README.zh-CN.md` 中 4 处细节（`轻量纯原生`、`macOS`、`就要铺满屏幕`、`Little Arc`、`既不想`、`挥之即去`），中英文内容与代码实现 100% 核对无误。

### 2. 交付追踪（Delivery Trace）
- **Commit SHA**: `9eb9b4c` (`docs: streamline bilingual READMEs and split out Play Manual & Building guide`)
- **远端推送**: `origin/main`（`d8da432..9eb9b4c`，含 5 份文档变更：`README.md`、`README.zh-CN.md`、`MANUAL.md`、`MANUAL.zh-CN.md`、`BUILDING.md`）
- **GitHub 仓库**: https://github.com/catclever/glint
