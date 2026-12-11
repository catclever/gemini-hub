---
id: master_multi_scene_prompts_integration_006
title: 将共用底座与多场景提示词(1/2/4)接入主小安引擎与调教控制台
status: in_review
priority: high
tags:
- xiaoan-v3
- multi-scene
- tuning-console
session: conversation://48f699ca-11b2-4407-8d17-fcec5c63192f
---

# 将共用底座与多场景提示词(1/2/4)接入主小安引擎与调教控制台

## 任务目标与背景
将「共用人物底座 + 共用表达规则 + 多场景独立提示词（场景 1/2/4）」正式接入 `xiaoan_v2/master/` 与本地 Web 调教控制台：
1. `models.py` / `store.py` / `prompt_compiler.py`：
   - 新增 `ScenePreset`（`id`, `name`, `description`, `prompt_text`, `temperature`, `top_p`, `max_tokens`, `updated_at`）；
   - 在 `PromptProfile` 增加 `shared_rules`，在 `MasterState` 增加 `compile_mode: "pure_scene" | "full_legacy"`（默认 `"pure_scene"`）与 `active_scene_id`；
   - 默认预置 `scene_1_daily_compact`（日常紧凑）、`scene_2_xiaoan_punished`（小安受罚特写）、`scene_4_kaelina_receiving`（公主作为承受者），完整保留「对公主第二人称您/你、禁第三人称她」与最新批注修正；
   - `compile_prompt()` 支持 `pure_scene` 模式（仅拼装 `persona_system` + `shared_rules` + 当前选中场景 + `PURE_YURI_GUARDRAIL`，零数值/零冗长分身注入）并完整兼容 `full_legacy` 模式；
2. `server.py` + `web/`：
   - 新增 `/api/scenes` CRUD 与 `POST /api/settings` 对 `compile_mode` / `active_scene_id` 的支持；
   - 聊天区上方增加一键场景切换胶囊（1/2/4 秒切）与模式切换（多场景纯核 / 全量状态注入），左侧 `Prompt 调教` 面板支持热编辑共用规则与各场景提示词。
3. 单元测试：保持既有 27 项测试全过，并补充多场景编译、场景 CRUD 与模式切换测试。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 `dev` 沙盒单测实测证据）：
  - `node --check .../web/app.js` -> `PASS`（退出码 0）；
  - 全内存单元与 ASGI/SSE 集成测试：`python -m unittest discover -s .../tests -p "test_*.py" -v` -> **`32 passed, 0 failed`（0.204s）**，完整覆盖 `ScenePreset` CRUD、`pure_scene` 与 `full_legacy` 双模式编译、场景采样参数接管、`/api/scenes` 接口以及既有全套状态/流式对话测试。
- **交付与环境流向**：10 个正式文件已由 `merger` 保留 `.bak` 备份并逐字节校验落盘至 `xiaoan_v2/master/`（零 `_task_006` 残留），等待用户本地调教台实机验收。
