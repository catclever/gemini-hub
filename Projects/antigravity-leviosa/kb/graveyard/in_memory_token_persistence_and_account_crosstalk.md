---
title: 内存凭据未释放与宽松匹配导致运行时串账号
description: 切换账号未重启 Language Server 会导致 Go 进程内存持续驻留旧账号 Token 与配额单例缓存，产生严重的运行时串账号现象；同时
  getActiveAccountInfo 宽松 OR 匹配存在跨文件混淆风险。
date: '2026-11-08'
---

# Post-Mortem: 内存凭据未释放与宽松匹配导致运行时串账号

## 问题现象
在客户端界面切换账号后，实际在 IDE 中使用模型（如 Claude）或查看配额时，发现仍然在调用旧账号，甚至消耗旧账号的额度，产生“串账号”与额度错位现象。

## 根本原因
1. **Language Server 内存凭证与配额单例驻留（核心致因）**：
   底层 Go 语言服务（`language_server`）在启动时通过 `tryRestoreToken()` 将 Token 加载进 `AuthClient`，并初始化全局单例 `retrieveUserQuotaSummaryCache`。服务未监听磁盘凭证文件变动。如果切换账号时未重启语言服务进程，语言服务在内存中依然完全停留在旧账号，导致前台显示新账号、后台调用旧账号的严重串号；
2. **活跃账号识别使用宽松 OR 匹配**：
   `account_manager.js` 中 `getActiveAccountInfo` 遍历归档时使用了 `if (matchByEmail || matchByRt)`。当邮箱匹配不严格时，可能以 Refresh Token 跨文件匹配到另一个账号，并在回写归档时将错误的 Token 写入该文件；
3. **前端 DOM 局部更新大小写敏感失效**：
   前端在更新额度卡片插槽时使用了严格全等 `el.getAttribute('data-email') === acc.email`。若 Google 邮箱在大小写格式上有差异，会导致目标 DOM 节点查找失败，卡片停留在陈旧数据。

## 防御措施与规范
1. **账号切换必须通过重启语言服务彻底刷新内存**：
   鉴于底层服务不存在磁盘 Token 变动热监听，切换账号必须销毁并拉起全新语言服务，彻底清除旧账号在内存中的所有会话与缓存；
2. **活跃账号校验必须严格单向隔离**：
   只要 `email` 存在，必须仅允许通过规整邮箱精确匹配（`normalizeEmail(item.email) === normalizeEmail(email)`），严禁与 `refresh_token` 进行宽松的 `OR` 混合匹配；
3. **前端 DOM 标识与匹配必须统一做 lowercase 规整**：
   无论是 `setAttribute('data-email')` 还是 `querySelector` 匹配，均须通过 `toLowerCase().trim()` 规整化比对，避免因大小写差异造成插槽错配或无法更新。
