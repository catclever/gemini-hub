---
id: fix_babel_translation_json_leak_216
title: 修复 Babel/Bsky 译文原始 JSON 泄漏并兼容旧卡片解包
status: in_review
priority: high
tags:
- backend
- babel
- atproto
- bugfix
session: f3658556-6644-463d-9bf8-8be0c186e017
---

# 修复 Babel/Bsky 译文原始 JSON 泄漏并兼容旧卡片解包

## 任务目标与背景
Fix raw {"translation": ...} JSON leakage into Bluesky/Babel cards caused by Gemini JSON mode mismatch.

1. In `core/llm/client.go`: keep `GenerateCompletion` unchanged for JSON callers, and add `GenerateTextCompletion(ctx, llmCfg, modelName, prompt)` sharing helper logic with `callGemini`/`callOpenAICompatible` without setting `ResponseMIMEType = "application/json"` or calling `CleanJSONText`.
2. In `modules/atproto/atproto.go`: pass `corellm.GenerateTextCompletion` to `babel.NewUniversalTranslator`.
3. In `core/babel/translator.go`: add `NormalizeTranslatedText(raw string) string` and apply it in `TranslateIfNeeded` to unwrap JSON objects (`translation`, `translated_text`, `text`, `result`, single-key string map) and truncated JSON strings (`{"translation": "...` with `\n`/`\"` unescaping).
4. In `storage.go` (`ParseCardFile`): apply `babel.NormalizeTranslatedText` to `card.TranslatedText` (and `card.Content` for `CardTypeBabel` when matching raw translation JSON) so legacy persisted cards heal on reload.
5. Add unit tests in `core/llm/client_test.go` and `core/babel/babel_test.go`. Verify with `go test ./core/llm/... ./core/babel/... ./modules/atproto/... .`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**: PVE 运行 `go test ./core/llm/... ./core/babel/... ./modules/atproto/... .` 全部通过（`Finnegan/core/llm`, `Finnegan/core/babel`, `Finnegan/modules/atproto`, `Finnegan/modules/atproto/fetcher`, `Finnegan/modules/atproto/publisher`, `Finnegan` 均 ok）。
- **交付追踪**: 改动已落盘 PVE `/root/Projects/Finnegan` 并通过 Mutagen 同步至 Mac 本地工作区（待公主界面实测确认后收口）。
