---
id: ai_botanist_multi_provider_google_support_030
title: AI 植物学客户端新增可选 provider 参数以原生支持 Google Gemini 与多协议直连
status: completed
priority: medium
tags:
- ai-client
- gemini
- openai
- config
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# AI 植物学客户端新增可选 provider 参数以原生支持 Google Gemini 与多协议直连

## 任务目标与背景
升级无 SDK 纯标准库客户端 tools/ai_botanist.py 支持多协议格式路由：不传额外参数时默认走 OpenAI 兼容格式 (/chat/completions)，传入 provider: google (或 gemini / google-interactions / anthropic) 时自动切换原生 Google Gemini REST 格式 (generateContent / Interactions v1，支持 x-goog-api-key 请求头、thinking 思维块过滤及可选 proxy 代理)。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：执行 `python3 tools/test_ai_botanist.py`（5/5 用例全部通过：`All tests passed!`），验证了无额外参数默认 OpenAI 兼容格式、`provider: "google"` 原生 `generateContent` 请求与思维块（`thought: true`）过滤、`google-interactions` 以及 `anthropic` 格式解析与空配置优雅降级。
2. **交付与环境流向**：已完成 `mutagen sync flush psy-garden` 同步并在 PVE 分支 `ai-botanist-integration` 提交 `f6f2074`。
