---
title: TaiChi Worker 模块级内存状态在 nocache=1 下被清空导致分块写盘静默失效
description: TaiChi nocache=1 会重载 Worker 模块清空模块级 CHUNK_SESSIONS，导致分块保存永远停在 received=1
  且返回 done:false 却被前端误判为成功。
date: '2026-12-10'
---

# TaiChi Worker 模块级内存状态在 nocache=1 下被清空导致分块写盘静默失效

## 现象
内置文件编辑器保存超过 2.25KB（`b64.length >= 3000`）的文件（如 Markdown 文档）时，前端提示“保存成功”且预览 DOM 更新，但磁盘文件完全没有变化，关闭重开后内容还原。

## 根因
1. 前端 `write_chunk` 请求携带 `&nocache=1`，TaiChi 网关每次请求都会清除 `require.cache` 并重新加载 Worker 模块。
2. `worker/antigravity_file_api.js`（以及 `worker/antigravity_kitty_api.js`）将 `CHUNK_SESSIONS = new Map()` 定义为模块局部变量，导致每收到一个分块都重新初始化为空 `Map`，`session.received` 永远停留在 `1`，永远不会进入 `received >= total` 的写盘分支，只返回 `{ success: true, done: false }`。
3. 前端 `writeFileToBackend` 未检查 `finalRes.done === true`，将 `{ success: true, done: false }` 误判为保存成功。

## 规范约束
1. 所有跨请求持久化的 TaiChi Worker 内存状态（如 `CHUNK_SESSIONS`）及定时清理器守卫，必须挂载到 `globalThis`（例如 `globalThis.__leviosaFileChunkSessions`）。
2. 分块上传接口的客户端必须显式断言最后一块返回 `res.success === true && res.done === true`，否则按失败报错。
