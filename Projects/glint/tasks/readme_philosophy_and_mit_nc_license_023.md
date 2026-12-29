---
id: readme_philosophy_and_mit_nc_license_023
title: 修订 MIT-NC（No Claude + 非商业）协议并将设计哲学与 Qled 姊妹生态融入中英文 README
status: completed
priority: high
tags:
- documentation
- license
- philosophy
session: conversation://c75f1e0a-002d-45de-99a5-1c165babf1e2
---

# 修订 MIT-NC（No Claude + 非商业）协议并将设计哲学与 Qled 姊妹生态融入中英文 README

## 任务目标与背景
Update LICENSE to MIT-NC (No Claude & Non-Commercial) and enrich README.md & README.zh-CN.md with the 4-pillar Design Philosophy, desktop efficiency paradigm, and Companion Project (Qled) comparison materials from the Philosophy Of Glint Comparison conversation, then push to GitHub and sync v0.1.0 Release notes.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **协议修正**：将 `LICENSE` 重写为 `MIT-NC License (MIT + No Claude + Non-Commercial)`，明确列出 Condition 1（No Claude / No Anthropic Use）与 Condition 2（Non-Commercial Use Only），同步修正 `README.md`、`README.zh-CN.md` 徽章与协议说明及 `v0.1.0` Release Notes。
- **哲学材料整合**：完整读取对话 `ee37aedc-6290-47de-a072-735c5d7564a6`（Philosophy Of Glint Comparison）的提炼成果，在 `README.md` 与 `README.zh-CN.md` 中新增「Design Philosophy / 设计哲学」（桌面效率范式 + 四大核心支柱）与「Companion Ecosystem / 姊妹生态」（Glint vs Qled 对比表与 `qled://open?path=~/.config/glint/config.json` 联动示例）。

### 2. 交付追踪（Delivery Trace）
- **Commit SHA**: `997bdb1` (`docs: clarify MIT-NC (No Claude + Non-Commercial) license and add design philosophy & Qled ecosystem section`)
- **远端推送**: `origin/main` (`5e21919..997bdb1`)
- **Release 同步**: `gh release edit v0.1.0` 已更新 `https://github.com/catclever/glint/releases/tag/v0.1.0` 协议说明。
