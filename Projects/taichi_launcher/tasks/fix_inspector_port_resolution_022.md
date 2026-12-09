---
id: fix_inspector_port_resolution_022
title: 优化寻星镜与 Cyber 调试端口探测：优先复用已记录端口并优雅降级 ps 反查
status: completed
priority: high
tags:
- inspector
- cdp
- port-resolution
- server-manager
session: 3ea16956-6738-4bff-a09a-c5599e60eb4f
---

# 优化寻星镜与 Cyber 调试端口探测：优先复用已记录端口并优雅降级 ps 反查

## 变更概述
统一改造 ServerManager 中的应用调试端口探测逻辑：新增 resolveDebuggingPort 方法，优先读取 activeInjectedApps 中已记录的可用 port，避免此前强依赖 ps 命令行反查主进程 PID 导致的提取失败与 500 报错；同时为寻星镜 handleInspectorActivate、evaluateCyberScript、reinjectActiveApps 及 LauncherGateway 提供一致的端口探测与降级能力。

## 验证结论
- [x] 核心逻辑已实现并通过验证
