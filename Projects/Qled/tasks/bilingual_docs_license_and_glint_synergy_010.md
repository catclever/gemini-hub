---
id: bilingual_docs_license_and_glint_synergy_010
title: 编写中英文 README、MIT-NC 协议与 Glint 双向联动演示文档
status: completed
priority: medium
tags:
- docs
- readme
- release
session: conversation://ee37aedc-6290-47de-a072-735c5d7564a6
---

# 编写中英文 README、MIT-NC 协议与 Glint 双向联动演示文档

## 任务目标与背景
文档与开源发布层：
1. 编写风格与 Glint 对齐的中英文 README（README.md + README.zh-CN.md）与 MIT-NC LICENSE。
2. 阐述与 Glint 共享的四大设计哲学、Source-First 零格式篡改 Live Preview 原理、JSON 语法校验红框防写坏机制，并建立与 catclever/glint 的双向互链。
3. 加入双项目联动演示场景：用 `open "qled://open?path=~/.config/glint/config.json"` 悬浮编辑 Glint 配置文件并演示 JSON 防写坏闭环。
4. 整理完整快捷键表与首次启动 Gatekeeper 说明，配合首次 Git 提交与 GitHub Release 发布。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 隐私与仓内净度扫描：`grep -rnE "fantaike|泛钛客|/Users/kael"` 在 `Sources/`、`WebEditor/`、`scripts/`、`Info.plist`、`Package.swift`、`README*.md`、`LICENSE`、`examples/` 全部 **0 命中**（`PRIVACY_CLEAN`）；14 个临时 `.bak` 备份与旧版 `dist/Qled.app` 已清除。
  - Release 打包验证：`bash scripts/package_release.sh` 成功产出 `Qled-v0.1.0-macos-arm64.dmg`（2.1M，SHA256 `f7912667739b702464ace4b3351ea420a3db35951205ee808e7acab58b22ecdd`）、`Qled-v0.1.0-macos-arm64.zip`（1.8M，SHA256 `d169f7f55327c4d49dbe5b65efa0aa84c4564ea2e2e852374c90871f238f17ab`）及 `SHA256SUMS.txt`。
  - 文档完整性：编写与 `catclever/glint` 风格对称的 `README.md`、`README.zh-CN.md` 与 `MIT-NC` `LICENSE`，完整覆盖四大设计哲学、冷暖双生对比表、Source-First 原理、JSON 守门员、`qled://open?path=~/.config/glint/config.json` 联动演示及快捷键表。
- **交付与环境流向**：
  - Git Commit：`ed1870a`（`main` 分支，24 files changed, 6864 insertions）已推送至公开仓库 `https://github.com/catclever/qled`（已配置 9 个 Topics）。
  - GitHub Release：`https://github.com/catclever/qled/releases/tag/v0.1.0`（附 DMG、ZIP、`SHA256SUMS.txt`，标记为 Latest）。
