---
id: diary_segment_live_recognition_marker_240
title: 为 :diary 写作纸增加多时段实时识别高亮与计数标记
status: completed
priority: medium
tags:
- diary
- frontend
- ux
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 为 :diary 写作纸增加多时段实时识别高亮与计数标记

## 任务目标与背景
保持现有“时段标记独占一行”的解析规则不变，仅在 `:diary` 写作纸模式中增加实时时段识别标记反馈：
1. 在 `frontend/src/lib/diarySegments.ts` 新增纯函数 `extractDiarySegmentHeaderSpans(text: string)`（识别可选行首 `:diary ` 前缀，使第一行 `:diary [18:30]` 单独成行时与落盘后解析完全一致），返回字符偏移 `[start, end)` 与标签信息；同步补齐 `diarySegments.test.ts` 单测。
2. 在 `frontend/src/components/omnibar/UrlMirroredTextarea.svelte` 复用现有像素级镜像高亮层，新增可选 `highlightDiarySegments` 开关（仅 `:diary` 写作纸开启），将已识别的 `[时段]` / `## 时段` 行以暖琥珀色柔和底色实时标记（与 URL 高亮兼容，不干扰中文 IME 输入）。
3. 在 `frontend/src/components/omnibar/WritingPaper.svelte` 的 `+ 时段` 旁显示轻量计数徽章（当 `explicitCount > 0` 时显示 `已识别 N 时段`），让写入时一眼确认是否生效。

不改动 `modules/diary/segments.go` 和既有独立行识别规则。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - `grep -q extractDiarySegmentHeaderSpans /root/Projects/Finnegan/frontend/src/lib/diarySegments.ts`：确认 Mutagen 已同步。
  - `cd /root/Projects/Finnegan/frontend && npm test`：**401 tests, 110 suites, 401 passed, 0 failed**（含新增 `extractDiarySegmentHeaderSpans` 两项单测）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：构建成功（136 modules transformed，`dist/assets/index.ba73462e.js` / `dist/assets/index.90ff0836.css`，耗时 2.02s）。
- **交付与环境流向**：
  - 改动已通过 Mutagen 双向同步至 PVE `/root/Projects/Finnegan`（保持独立行识别规则不变，未改动 `modules/diary/segments.go`，暂未执行 `git commit` 或打包 `/Applications/Finnegan.app`）。

- **macOS 本地打包与安装**：
  - 执行 `./scripts/build_finnegan.sh --all --install`（耗时 46s，退出码 0）：主程序 `Finnegan.app`（20M）与 `curio.plugin` / `agora.plugin` 已通过 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
