---
id: leviosa_service_manager_worker_134
title: 实现 Leviosa 服务管理 TaiChi Worker API
status: completed
priority: high
tags:
- worker
- taichi
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 实现 Leviosa 服务管理 TaiChi Worker API

## 任务目标与背景
在实装目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/service_manager_api.js` 实现 TaiChi Worker API，封装 `envctl.py --json`，遵循 `globalThis` 短缓存（禁止模块级状态）与 `payload_b64` 先 `decodeURIComponent` 再解码规范，支持 `list`、`control`、`pin`、`open_config` 及测试覆盖。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `dev` 单测：`cd /Users/kael/Library/Services/taichi/apps/com.google.antigravity && node --check worker/service_manager_api_task_134.js && node --test worker/test_service_manager_api_task_134.js` -> `15 passed, 0 failed, 0 skipped`。
   - 合并后 TaiChi 实机接口联调：`curl "http://127.0.0.1:9216/api/script/apps/com.google.antigravity/worker/service_manager_api?action=list&includePve=1&nocache=1"` 返回 `success: true`, `pve_reachable: true`, `counts: {"running": 1, "total": 1}`，二次请求命中 `globalThis` 短缓存 (`cached: true`)。
2. **交付与环境流向**：
   - 已合入实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/service_manager_api.js`。
