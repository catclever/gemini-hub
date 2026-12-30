---
id: fix_tun_proxy_and_webview_mail_latency_013
title: 修复 TUN 模式下代理反向降级与 Gmail 邮件打开加载缓慢
status: completed
completed_at: 2026-12-30T07:56:17.570Z
priority: high
tags:
- proxy
- tun
- webkit
- performance
- gmail
session: conversation://64c3a5fa-b802-4fbe-b819-f259a9540981
---

# 修复 TUN 模式下代理反向降级与 Gmail 邮件打开加载缓慢

## 任务目标与背景
修复 Glint 在 TUN 模式下的代理反向降级与 Gmail 邮件加载缓慢问题：
1. ProxySettings.swift：新增 POSIX getifaddrs 活跃代理 TUN 检测 isMacOSProxyTUNActive()（识别 198.18.0.0/15, 28.0.0.0/8, 172.19.0.0/16 与 IPv6 fdfe:dcba:9876::/48，排除 Tailscale 100.64.0.0/10 与常规内网段）；在 isSystemProxyEnabled() || isProxyTUNActive() 时返回 .direct 避免反向挂载纯 TCP httpCONNECTProxy；增强 RPC_PROXY_DEST_OVERRIDE 动态端口过滤。
2. ToolWindowController.swift & PeekWindowController.swift：设置 isFraudulentWebsiteWarningEnabled = false 消除 SafeBrowsing XPC 阻塞；按 UUID 缓存 WKWebsiteDataStore 并支持 .direct 时清空 proxyConfigurations；为 decidePolicyFor navigationAction 增加非弹窗非 ⌘+Click 的子帧/非链接跳转快速短路。
3. TrackpadPinchMonitor.swift：将 /tmp/glint_pinch.log 同步磁盘写入与非 Key 窗口统计收敛至 GLINT_PINCH_DEBUG=1 开关下。
参考知识库：kb/webkit_proxy_and_hotkey.md, kb/architecture_spec.md, kb/playbook.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：`dev` 子代理于沙盒独立副本执行 `swift build --disable-sandbox && swift test --disable-sandbox` 一次性全量通过（`Executed 85 tests, with 0 failures (0 unexpected) in 0.035 (0.045) seconds`，含 `ProxySettingsTests` 10 项测试全部通过）；`merger` 逐字节校验合入 5 个文件并清理草稿。
2. **交付与环境流向**：执行 `bash scripts/build_app.sh --release && open -g /Users/kael/Projects/glint/build/Glint.app && pgrep -fl Glint` 完成 Release 编译（`Build complete! (36.04秒)`）、ad-hoc 签名与 `lsregister -f` 注册，并拉起新实例（PID `58461`：`/Users/kael/Projects/glint/build/Glint.app/Contents/MacOS/Glint`），待用户在 TUN 模式下实测 Gmail 打开邮件体验。
