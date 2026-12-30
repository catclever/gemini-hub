---
id: multichar_e2e_verify_and_kb_record_101
title: 多角色注册表 Phase 4：端到端与 Chrome 浏览器回归验收及规范沉淀
status: completed
priority: medium
tags:
- verification
- multi-character
- phase4
session: conversation://03779dd3-2f43-41ed-a4f2-26d8bc82148f
---

# 多角色注册表 Phase 4：端到端与 Chrome 浏览器回归验收及规范沉淀

## 任务目标与背景
Phase 4 (depends on Phase 1-3): Full regression suite + real browser Chrome visual/interaction QA verifying xiaoan & kaelina zero regression and Live 2.0 multi-character pipeline end-to-end readiness; record finalized multi-character architecture spec into kb/ and operational recipe into kb/playbook.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **真实浏览器回归与视觉验收**：在 `http://127.0.0.1:18090/` 实测 Live 2.0 舞台，确认 `小安 Xiaoan` 与 `公主 Kaelina` 120 FPS 渲染清晰（无穿模/无紫染/无背脊破洞/头身肤色自然过渡）、双角色切换与表情/衣橱切换 **0 Console/WebGL 报错**、`/assets/characters/characters_index.json`（HTTP 200）正常驱动注册表与内置全能力按钮（`⚡ Live`/`🎞️ 离线` 与 `3D 精模头`/`2D 精绘头` 均正常可用）；同时注记端口 `18090` 上仍驻留旧版 `server.py` 进程（`/api/characters` 回退静态索引零报错，重启舞台进程后 `GET /api/characters` 即生效）。
- **知识库与运维手册沉淀**：已通过 `knowledge-manager` MCP 归档 `kb/zoetrope_multichar_registry_and_onboarding_pipeline_spec.md`（同步 2 条防坑红线至 `grave.md`）并更新 `kb/playbook.md` 第 4 节 `scripts/add_character.py` 标准接入配方。
- **后续真实角色联调就绪**：新角色资产备好后，按 `assets/characters/character_spec_template.json` 填表并运行 `scripts/add_character.py` 即可零代码改直接入舞台。
