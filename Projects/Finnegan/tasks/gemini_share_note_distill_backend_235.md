---
id: gemini_share_note_distill_backend_235
title: 实现 Gemini 分享链接中文清洗与 LLM 提炼为 Note 后端管线
status: completed
priority: high
tags:
- backend
- webcapture
- note
session: conversation://e6fbcc67-6293-413a-b45b-48412749ee26
---

## 需求目标
实现 `share.gemini.google`（及通用网页/对话）抓取、中文/新 DOM 噪点清洗、可选 LLM 提炼为结构化 Note 的后端管线与 Wails 绑定。

## 技术方案与落点
1. **`core/webcapture/extractor.go`（中文与新 DOM 兼容 + Frontmatter Tags）**:
   - 扩展 `isGenericSiteTitle`：补充中文/多语种 Gemini 泛化标题（`gemini - 直接体验 google ai 黑科技`、`此对话是使用 gemini 创建的`等）。
   - 扩展 `PreprocessGeminiShare` & `IsGeminiShare`：
     - 同时匹配英文（`##### You said`、`Gemini may display inaccurate info`、`Your privacy & Gemini Apps`）与中文分享页文本（`你说`、发布时间头 `基于 ... 创建 ...` / `发布时间：...`、`Gemini 可能会显示不准确的信息`、`你的隐私权与 Gemini 应用`）；
     - 清洗界面控件残留（`登录`、`举报`、`下载代码`、`复制代码`、`Download`、`Copy code`、`Show thinking`、`Hide thinking`、`显示思路`、`隐藏思路`、`Opens in a new window`、`在新窗口中打开`）；
     - 保留并规范化引用回复块（`已提交的引用内容` / `Quoted`）为标准 Markdown `> ...` 引用。
   - 更新 `FormatNoteCard` 支持可选 `tags []string`，写入 YAML frontmatter `tags: [...]`（确保与 `storage.go` 解析一致）。
2. **`core/webcapture/fetcher.go`**:
   - 支持针对已知客户端渲染分享域名（`gemini.google.com/share/*`, `share.gemini.google/*`）附加适当 Jina Reader 请求头（如 `X-Wait-For-Selector` 或充足 `X-Timeout`），保持现有 fast-fail 错误分类。
3. **`core/webcapture/synthesizer.go`（新增纯领域提炼器）**:
   - 复用 `core/llm.GenerateCompletion`（入参 `module.LLMConfig`），定义 `SynthesizedNote { Title, Summary, Body, Tags }`；
   - 提示词要求：提炼为一句话核心结论 + 结构化 Markdown 要点/排错步骤，**严格保留完整命令行、配置、文件路径与代码块**，不附带冗余原始问答流水账；
   - 优雅降级：若 `llmCfg.APIKey == ""` 或调用/JSON 解析失败，安全降级为清洗后的原文 Markdown，并返回 `Synthesized: false`。
4. **`core/webcapture/pipeline.go`**:
   - 新增 `CaptureAsNote(ctx, targetURL, llmCfg, distill bool)` 与 `ProcessContentAsNote(...)`，`ProcessedCard` 增加 `Tags []string` 与 `Synthesized bool`。
5. **`app_capture.go` & `app_webcapture.go`**:
   - `CaptureNoteWithSource`（`app_capture.go`）将提取到的 `tags` 写入 YAML frontmatter `tags:`（与 `storage.go` 一致）；
   - `app_webcapture.go` 扩展 `URLParseResult`（增加 `Tags []string`、`Synthesized bool`），新增 `ParseURLAsNote(urlStr string, distill bool) (*URLParseResult, error)` 与 `CaptureURLAsNote(urlStr string, distill bool) (*Card, error)`，保留 `ParseURL` 与 `CaptureURL` 向后兼容；
   - 同步更新 `frontend/wailsjs/go/main/App.d.ts`、`App.js`、`models.ts`（如有需要）。
   - 维持 Note 原则：继续在 `app_events.go` 跳过 `KeywordEngine`。

## 相关知识文档
- `~/.gemini/Projects/Finnegan/kb/knowledge.md`（第 13 节 Note Cards 架构、第 4 节 Shared Core LLM）
- `~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`（2.0 Go 后端 Wails 入口模块化规范）

## 验收标准
- `go test ./core/webcapture/... .` 在 PVE 上全部通过，覆盖中文 Gemini 分享页清洗、引用回复保留、LLM 提炼成功与未配置降级、`.note.md` frontmatter `tags` 与 `source_url` 落盘。

## 验证结论
1. **质量验证（PVE 实测）**：
   - `go test -timeout 60s -v ./core/llm ./core/webcapture/...`：`Finnegan/core/llm`（`0.006s`）与 `Finnegan/core/webcapture`（`0.021s`）全部通过，覆盖中文 Gemini 分享页清洗、引用块保留、嵌套代码块 JSON 提炼与未配置 LLM 降级。
   - 根包 `Finnegan` 中所有 WebCapture / Note 用例（`TestParseURL*`、`TestCaptureNote*`、`TestCaptureURLAsNote*`）全部通过；根包总退出码 1 仅因独立子模块 `TestCurioExternalPlugin_ClosedLoop` 在 PVE 访问 `proxy.golang.org` 发生网络 EOF。
2. **交付追踪**：
   - 14 份后端与 Wails 绑定文件已合并至主工作区并同步 PVE（同时在 `core/llm/client.go` 补充了嵌套代码块 JSON 抽取修复），尚未执行 Git 提交（待用户端到端验收）。

- **用户端到端验收**：2026-12-23 在 `/Applications/Finnegan.app` 上实测 `https://share.gemini.google/pRlTpq3ZaZKQ` 已确认通过（结合 #238 EOF 重试与 #239 空壳拦截修复）。
