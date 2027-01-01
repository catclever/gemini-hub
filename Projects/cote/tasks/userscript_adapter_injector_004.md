---
id: userscript_adapter_injector_004
title: 实现外置站点适配器与 WKUserScript 半自动注入引擎
status: backlog
priority: high
tags:
- mvp
- userscript
- adapter
session: null
---

# 实现外置站点适配器与 WKUserScript 半自动注入引擎

## 任务目标与背景
实现外置可配置站点适配器（~/.config/cote/adapters/*.json）与 WKUserScript 安全注入机制，支持标准 input/textarea/contenteditable 填充与框架事件派发（input/change），返回字段级命中结果与失败诊断；严格禁止自动点击最终发布/提交按钮。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
