---
id: master_web_console_v21_integration_012
title: Master Xiaoan Web 控制台接入 v2.1 双脑引擎与轻量化服装黑板
status: in_review
priority: high
tags:
- master-xiaoan
- web-console
- v2.1
- dual-brain
session: conversation://9680b848-c0b4-4c29-ab0e-bfad0f477844
---

# Master Xiaoan Web 控制台接入 v2.1 双脑引擎与轻量化服装黑板

## 任务目标与背景
将本地 Starlette 后端 (xiaoan_v2/master/server.py) 与 Web 调教控制台 (127.0.0.1:9217, xiaoan_v2/master/web/) 正式接入 v2.1 双脑状态引擎、轻量化物理/服装黑板及三槽位可配置模型路由（默认 OpenRouter deepseek-v4.1-flash 左脑 + kimi-k3.2-flash 右脑，保留 dolphin-venice 降级、Orion Bridge 与 Mock 离线调试模式），同时保持全部既有 API 与测试 100% 向后兼容。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 合并后全量单测（唯一一次运行）：`xiaoan_v2/master/.venv/bin/pytest xiaoan_v2/master/tests -q` → **`54 passed, 0 failed in 0.38s`**（7 项新增 v2.1 服务端/SSE/黑板/OpenRouter Mock/故障转移/回滚测试 + 全部 47 项既有 `core / state_engine / server / v21_engine` 测试全绿零回归）。
  - 前端语法检查：`node --check xiaoan_v2/master/web/app_task_012.js` → `NODE_CHECK_OK`（exit code `0`）。
- **交付与环境流向**：
  - 合并更新（均保留 `.bak.*` 备份）：`xiaoan_v2/master/store.py`、`server.py`、`web/index.html`、`web/app.js`、`web/styles.css`。
  - 新增测试：`xiaoan_v2/master/tests/test_master_server_v21.py`。
  - 遵循按需启动原则，暂未自动拉起本地预览进程；待公主下令启动 `127.0.0.1:9217` 实机体验并验收后标记 `completed` 并静默清理 `dev` 子代理。
