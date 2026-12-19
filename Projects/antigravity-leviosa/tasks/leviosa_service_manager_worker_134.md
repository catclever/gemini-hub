---
id: leviosa_service_manager_worker_134
title: 实现 Leviosa 服务管理 TaiChi Worker API
status: backlog
priority: high
tags:
- worker
- taichi
session: null
---

# 实现 Leviosa 服务管理 TaiChi Worker API

## 任务目标与背景
在实装目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/service_manager_api.js` 实现 TaiChi Worker API，封装 `envctl.py --json`，遵循 `globalThis` 短缓存（禁止模块级状态）与 `payload_b64` 先 `decodeURIComponent` 再解码规范，支持 `list`、`control`、`pin`、`open_config` 及测试覆盖。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
