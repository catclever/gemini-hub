---
id: keyword_engine_llm_fallback_and_chatlog_anchor_fix_169
title: 修复四维锚点引擎 LLM 配置兜底机制与长对话卡片锚点生成
status: completed
priority: high
tags:
- keywords
- cognitive-anchors
- llm-config
session: a7e1abea-c394-4fea-be6b-24785dd425cc
---

# 修复四维锚点引擎 LLM 配置兜底机制与长对话卡片锚点生成

## 任务目标与背景
修复 getLLMConfig 仅检索 default 导致当配置使用自定义名称（如 satan_gemini）时 KeywordEngine APIKey 为空从而静默跳过锚点提取的问题；完善 keywords 模块配置绑定与 Gemini 智能兜底，并对现有未生成四维锚点的长对话卡片进行补提。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

- 同步排查并消除了 `modules/atproto/atproto.go` 中的同类隐患：当未配置 `distiller` 或 `default` 时，自动兜底至有效 Gemini 实例或其他有效 LLM。
