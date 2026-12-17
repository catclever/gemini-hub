---
id: model_search_disk_persistence_101
title: 修复重启后模型 Star 与常用记录因动态端口 localStorage 隔离丢失
status: completed
completed_at: 2026-12-07 02:56:51.852000+00:00
priority: high
tags:
- bugfix
- model-selector
- persistence
- taichi
session: conversation://8ed3fdc7-8a93-41ed-9e51-a288c19ec814
---

# 修复重启后模型 Star 与常用记录因动态端口 localStorage 隔离丢失

## 任务目标与背景
修复重启后模型选择器 Star 置顶与常用模型记录丢失的问题。

## 根因定位
- Antigravity Language Server 每次重启分配动态本地端口（`https://127.0.0.1:<port>`），导致浏览器 Origin 发生变化，原本仅存于 `localStorage`（`leviosa_model_search_prefs_v1`）的 Star 与常用记录被新 Origin 隔离为空。

## 解决方案
1. 新增 TaiChi Node Worker `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/model_search_prefs_api.js`，将 `{ pinned, recent }` 原子落盘至 `~/.gemini/antigravity/model_search_prefs.json`（支持 `action=get` 与 `action=save&payload_b64=...`）。
2. 在 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js` 升级为双层持久化：初始化/首次打开时异步向 worker 拉取磁盘偏好并回填内存与当前端口 `localStorage`（若磁盘尚无文件但当前端口 `localStorage` 有记录则自动迁移落盘）；每次 Star 或切换模型时先同步更新 L1 `localStorage`，再带序列号保护异步落盘。

## 参考知识库
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/electron_cross_port_navigation_and_ls_killing.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/cdp_direct_debugging.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（等待用户最终验收）
- **沙盒语法与单测（由 `dev` 单次执行复用）**：
  - `node --check` 校验 `worker/model_search_prefs_api_task_model_search_disk_persistence_101.js` 与 `web/model_search_task_model_search_disk_persistence_101.js` 退出码 `0`。
  - `node --test .../scratch/test_model_search_disk_persistence_101.mjs`：**20 passed, 0 failed, 0 skipped**，覆盖 Worker `get`/`save`/原子落盘/去重截断/损坏文件/异常 `payload_b64`、跨模块 `encodePrefsPayloadB64Url`↔`decodePayloadB64` UTF-8 往返、前端双层持久化、首次本地迁移及 `prefsMutationSeq` 防并发覆盖守卫。
- **线上 CDP 跨端口重启模拟实测**：
  - `fetchRemotePrefs()` 首次连通 TaiChi Worker (`beforeDisk.ok: true`)；`saveRemotePrefs()` 写入测试 Star (`model:gemini-4-neon-xhigh`) 与常用 (`model:gemini-4-carbon-high`) 返回 `ok: true`；
  - 清空当前端口 `localStorage`（`clearedLocal: { pinned: [], recent: [] }`）并重新执行 `mod.initModelSearch()`，自动从 `~/.gemini/antigravity/model_search_prefs.json` 回填 `hydratedLocal`，呼出面板实测 `pinnedBtnsRendered: ["Gemini 4 Neon"]`（Star 置顶图标亮起），`Esc` 正常关闭并已恢复测试前原有偏好。
- **运行目录交付路径**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/model_search_prefs_api.js`、`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（已备份 `model_search.bak.js`；待用户验收后同步推送至 Git 仓库）。

## 交付与同步流向记录
- **同步文件**：`web/model_search.js`、`worker/model_search_prefs_api.js`（一并随 `#124` 合并提交至 `/Users/kael/Projects/antigravity-leviosa`）。
- **Commit SHA**：**`731203d`**（`fix(quota,model-search): persist prefs on disk and fix model/account quota queries (#101, #124)`）
- **推送目标**：`origin/main`（`https://github.com/catclever/antigravity-leviosa.git`，`1fcc74c..731203d main -> main`）
