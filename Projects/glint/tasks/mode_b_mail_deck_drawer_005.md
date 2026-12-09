---
id: mode_b_mail_deck_drawer_005
title: 'Mode B v1: keep-alive drawer with hibernation, Decks and scrollable rail (Mail
  deck)'
status: completed
priority: high
tags:
- mode-b
- drawer
- phase2
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# Mode B v1: keep-alive drawer with hibernation, Decks and scrollable rail (Mail deck)

## 任务目标与背景
Mode B v1：常驻工具抽屉，只做「邮箱」一个 Deck，但 Deck + 可滚动侧栏的结构一次搭好。默认全部休眠（闲置 5 分钟），右键可以钉住或单独设置休眠时间；持久化存储，支持按 profile 隔离（163 VIP）；全局 ⌥Space / ⌥1~9；外链弹 Mode A，⌘+点击交给 Zen。

设计蓝图：`~/.gemini/Projects/glint/docs/mode_b_drawer_design.md`
相关知识库：`kb/architecture_spec.md`、`kb/webkit_proxy_and_hotkey.md`、`kb/playbook.md`、`kb/graveyard/*`

## 验证结论
（待定）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（单测 + 打包前审查）
- **质量（单测与 Swift 6 编译）**：`dev` 子代理在独立隔离复制树 `scratch/glint_005` 执行：
  1. `CLANG_MODULE_CACHE_PATH=/tmp/glint_005_modcache TMPDIR=/tmp swift build --disable-sandbox --scratch-path /tmp/glint_005_spm --package-path /Users/kael/.gemini/antigravity/brain/cd224f8c-5238-4056-8a70-6a0f9d88b2c2/scratch/glint_005` → `Build complete! (11.26秒)`，0 错误 0 Swift 6 并发警告；
  2. `... swift test --disable-sandbox ...` → `Executed 49 tests, with 0 failures (0 unexpected)`。
- **合入记录**：`merger` 子代理已将 `PeekPanel.swift` / `PeekWindowController.swift` / `GlintApp.swift` 原版备份至 `.drafts/backups/`，并将全部 7 份 `_task_005` 草稿按 SHA-256 校验合入 `Sources/Glint/`，源码目录无任何草稿或 `.bak` 残留。
- **待实机验收**：即将生成配置、`build_app.sh` 打包并执行 Mode A/B 分流及在屏窗口层级验证。

## 实机验收结果
- **打包与在屏窗口实测**：`bash scripts/build_app.sh` 编译打包成功（4.93s），`verify_mode_b.sh` 验证 `WKWebsiteDataStore(forIdentifier:)` 持久化正常、URL 冷启动仅弹 Mode A（layer=4）、无 URL 启动仅弹 Mode B（layer=3 贴右 624pt）、Mode B 开启时外链弹 Mode A 浮于上层（layer=4 > layer=3）。
- **三指捏合硬件实测**：`/tmp/glint_pinch.log` 记录用户在实机触控板成功触发两次三指内收关闭（`ratio=0.607 TRIGGERED`、`ratio=0.616 TRIGGERED`）。
- **用户验收**：用户反馈「我觉得还不错了」，确认通过并进入 Mode B 进阶能力（Ferdium 全量迁移、Bitwarden `rbw` 填充、子标签与 OAuth 弹窗）。
