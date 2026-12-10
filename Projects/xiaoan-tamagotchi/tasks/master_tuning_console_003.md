---
id: master_tuning_console_003
title: Phase 1B：主小安本地 Web 调教控制台（Starlette + SSE + 透明仪表盘）
status: in_review
priority: high
tags:
- xiaoan-v3
- phase-1
- tuning-console
session: conversation://48f699ca-11b2-4407-8d17-fcec5c63192f
---

# Phase 1B：主小安本地 Web 调教控制台（Starlette + SSE + 透明仪表盘）

## 任务目标与背景
Xiaoan V3 Phase 1B（依赖 Task 1A `master_xiaoan_core_engine`）：构建主小安本地 Web 调教控制台（Starlette HTTP + SSE 后端与轻量单页前端，默认绑定 `127.0.0.1:9217`）。

核心功能：
1. 右侧流式对话区：直连 Orion-26B / Mock 模式的实时流式回复、重新生成、回滚上一轮、清空对话、完整 Prompt 透视抽屉、端点与温度/采样参数切换；
2. 左侧全透明调教仪表盘：人设 Prompt 热编辑与预设保存、模拟 `OPEN` 分身勾选开关与「重新唤醒主小安」按钮、`kaelina_status` 实时滑块与反推就绪指示、长期心理认知与历史罪状账本 CRUD；
3. `xiaoan_v2/master/tests/test_master_server.py`：使用 `starlette.testclient.TestClient` 进行全内存 ASGI 与 SSE 接口测试。

参考 KB：`kb/orion_cloud_bridge_spec.md`、`kb/playbook.md`、`kb/graveyard/colab_koboldcpp_pitfalls.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 `dev` 沙盒单测实测证据）：
  - 前端语法校验：`node --check "$STAGE/xiaoan_v2/master/web/app.js"` -> `OK`；
  - 全内存 ASGI 与 SSE 单测：`PYTHONPATH=".../staging_pkg" /Users/kael/Projects/xiaoan/xiaoan-tamagotchi/mcp_server/.venv/bin/python -m unittest -v xiaoan_v2.master.tests.test_master_server` -> **`10 passed, 0 failed, 0 errors`（0.083s）**，完整覆盖静态托管、状态与健康检查、内存态 Token 零落盘隔离、`kaelina_status` / Prompt 预设 / 仅 OPEN 分身过滤、认知与账本 CRUD 以及 `boot / stream / regenerate / rollback / clear` 全链路 SSE 流程。
- **交付与环境流向**：5 个正式文件已由 `merger` 逐字节校验落盘至 `xiaoan_v2/master/`（零 `_task_003` 残留），等待用户本地启动实机验收与调教。
