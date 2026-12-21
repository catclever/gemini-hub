---
id: remove_multi_account_switcher_136
title: 移除多账号快速切换与账号面板额度刷新并清理缓存账号
status: completed
priority: high
tags:
- security
- cleanup
- risk-control
session: conversation://0a7d62d0-1113-4047-aef5-4d60568a3dbd
---

# 移除多账号快速切换与账号面板额度刷新并清理缓存账号

## 任务目标与背景
应用户要求，彻底移除多账号快速切换与账号面板额度刷新功能（消除并发 OAuth/Quota 直连突发请求、伪造 UA/TLS 指纹错配、代理回退直连、逆向官方 OAuth client 凭证、伪造 id_token、跨账号 protobuf 克隆与 pkill 重启等核心风控源），并删除本地缓存的 Ra fo (fora.igrice865@gmail.com) 与 sen tao (taosen0017@gmail.com) 账号档案。保留 model_search.js 基于原生 language_server 的额度查询浮层。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（命令与实证）
- 双端源码（`/Users/kael/Projects/antigravity-leviosa` 与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity`）均已移除：
  - `web/main.js`：`initAccountLoginInject` 的 import 与调用（-4 行）
  - 删除：`web/account_login_inject.js`、`worker/account_manager.js`、`scripts/extract_oauth_clients.py`、`oauth_clients.example.json`（及 `taichi` 侧遗留 `worker/account_manager.bak.js`）
  - 文档同步：移除 `README.md` 与 `README_zh.md` 的第 15 节说明；保留 `.gitignore` 的 `*oauth_clients.json` 作为防误提交护栏
- 语法与引用检查：`node --check web/main.js`（双端均 exit 0）；`grep -rn "account_login_inject\|account_manager\|extract_oauth_clients" web worker scripts` 输出 `clean: no active refs`。
- 本地缓存账号清理：已删除 `~/.gemini/.accounts/fora.igrice865@gmail.com.json`（`Ra fo`）与 `~/.gemini/.accounts/taosen0017@gmail.com.json`（`sen tao`）；其余文件（`kaelina1029@gmail.com.json`、`saint.archangel.satan@gmail.com.json`、`oauth_clients.json`）暂保留未动。

### 2. 交付痕迹
- 状态：本地双工作区已同步修改（未 commit/push，因工作区存在用户先前的其他未提交改动 `web/file_editor.js`、`worker/antigravity_file_api.js`、`worker/antigravity_kitty_api.js`）。
- 关联：`remove_multi_account_switcher_136`。

### 3. 追加本地残留清理
- 已删除死文件：`~/.gemini/.accounts/oauth_clients.json`（保留 `kaelina1029@gmail.com.json` 与 `saint.archangel.satan@gmail.com.json`）。
- 已删除 `~/Library/Application Support/Antigravity/User/globalStorage/state.vscdb.backup.[0-9]*` 共 **104** 个切号时间戳备份，释放 **335.6 MB**（保留 `state.vscdb`、`state.vscdb.backup` 与 `storage.json`）。

### 4. 最终残留清理与远端推送
- 已删除 `~/.gemini/.accounts/kaelina1029@gmail.com.json` 与 `~/.gemini/.accounts/saint.archangel.satan@gmail.com.json`（目录现已清空）。
- 已删除 `taichi/apps/com.google.antigravity/web/main.bak.js` 与 `taichi/apps/com.google.antigravity/web/archives/lost_conversations_fts_backup_20261127.json`。
- 已推送提交 `485bb47` 至 `origin/main`（`a59e2fb..485bb47 main -> main`，并已设置 `main` 跟踪 `origin/main`）。
