---
id: peek_proxy_position_render_tuning_004
title: 'Mode A: proxy config, top-right placement, smaller size, WebKit render hardening'
status: completed
priority: medium
tags:
- mode-a
- type1
- tuning
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

## 改动
- `~/.config/glint/config.json` → `{"proxyUrl": "http://127.0.0.1:7898"}`（实测 http 0.69s vs socks5 3.97s，因为 socks5 走本地 DNS）
- `GlintTheme.defaultPeekSize` 960×720 → 800×540
- 新增 `peekHorizontalBiasFromLeft = 0.86`；`peekVerticalBiasFromBottom` 0.58 → 0.94（偏右上角，用户已确认）
- `PeekWindowController`：Safari 17.6 UA、显式 `allowsContentJavaScript`、`webViewWebContentProcessDidTerminate` 自动重载
- 更新 `GlintThemeTests` 断言（右上偏置、新默认尺寸）

## 验证结论
- 质量：`swift test` → 24/24 通过，0 失败；`build_app.sh` 成功；用户在实机确认位置 OK，Google/Baidu 秒开
- 交付：未提交（仓库还没有任何 commit）
- 备注：Mode A 冷加载 GitHub 慢属于预期（ephemeral 没有缓存，多个 CDN 域名都要建 CONNECT 隧道）。按用户要求，以后不再拿 GitHub 做测试。
