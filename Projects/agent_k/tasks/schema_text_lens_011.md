---
id: schema_text_lens_011
title: 在 @agent-k/core 实现通用 ZodSchema ↔ 文本边界透镜 (lens)
status: in_review
priority: high
tags:
- core
- lens
- zod
- pve
session: conversation://680ef3d2-b467-4190-b452-879666a5f76a
---

# 在 @agent-k/core 实现通用 ZodSchema ↔ 文本边界透镜 (lens)

## 任务目标与背景
在 `@agent-k/core` 中实现通用 `ZodSchema ↔ 文本` 边界转换协议（`core/src/lens/`），补全 `core/src/schema.ts` 的嵌套 `ZodObject` / `ZodEnum` 支持与可选 `lens` 元数据，`store.ts` 暴露 `getSchema()`，并配备完整 Vitest 单测验证往返保真、宽容词法自愈、单块隔离与截断/误删护栏。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (PVE Dev 实测复用)
- **质量与功能验证**：PVE 代理在 `/root/Projects/agent_k/core` 执行 `npx vitest run && npm run build` 全部通过：4 个测试文件共 **28/28 passed**（其中新增 `tests/lens.test.ts` **9/9 passed**），`tsc && vite build` 零报错生成 `dist/index.js`、`dist/index.d.ts` 及 `dist/lens/*.d.ts`，`core/src/` 下 `.js` 残留文件为 `0`。
- **交付与环境流向**：已通过 `mutagen sync flush agent-k` 同步至本地 Mac 工作区；当前改动保留在 PVE `/root/Projects/agent_k/core` 工作区待公主验收后提交。
