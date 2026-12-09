---
id: support_pure_remote_theme_color_resolution_067
title: 支持纯远端项目与斜杠格式主题色解析服务升级
status: completed
priority: medium
tags:
- theme
- worker
- pure-remote
session: ebe0d8a7-a750-48c5-a6d2-d4df69cdebf3
---

# 支持纯远端项目与斜杠格式主题色解析服务升级

## 变更概述
升级 Antigravity 注入插件的主题色解析服务，使其支持已删除本地源码目录的 Pure-Remote 纯远端项目：
1. 修复 owner/repo 斜杠项目名归一化（提取候选名列表，优先 repo 名再 owner 名）；
2. directCandidates 中加入 ~/.gemini/Projects/<projectName> 中央元数据目录；
3. 新增 IRON_RULES.md / kb/knowledge.md 文本正则兜底提取主题色。

## 验证结论
- [x] 核心逻辑已实现并通过验证
