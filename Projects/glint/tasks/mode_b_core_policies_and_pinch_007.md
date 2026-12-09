---
id: mode_b_core_policies_and_pinch_007
title: 'Mode B Core: GlintConfig, HibernationPolicy, DrawerLinkPolicy & PinchGestureDetector'
status: completed
priority: high
tags:
- mode-b
- core
- tests
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# Mode B Core: GlintConfig, HibernationPolicy, DrawerLinkPolicy & PinchGestureDetector

## 任务目标与背景
Mode B Core（Task A）：在 `GlintCore` 中实现 Mode B 几何令牌扩展、声明式配置与档案 UUID 解析、默认休眠策略、抽屉链接分流策略、触控板三指捏合检测状态机及完整单元测试。

设计蓝图：`/Users/kael/.gemini/Projects/glint/docs/mode_b_drawer_design.md`
架构规范：`/Users/kael/.gemini/Projects/glint/kb/architecture_spec.md`、`kb/webkit_proxy_and_hotkey.md`

## 目标产物
- `Sources/GlintCore/GlintTheme.swift`（扩展 Mode B 布局与 Pulse Amber 边框令牌）
- `Sources/GlintCore/GlintConfig.swift`（容错 Codable、默认 邮箱 Deck、SHA-256 固定 UUID、UserDefaults 工具覆盖项）
- `Sources/GlintCore/HibernationPolicy.swift`（未加载/活跃/休眠状态与默认 5 分钟闲置判定、App Nap 防休眠条件）
- `Sources/GlintCore/DrawerLinkPolicy.swift`（eTLD+1 根域归属、SSO/iframe 放行、外链弹 Mode A、⌘+点击/白名单转 Zen）
- `Sources/GlintCore/PinchGestureDetector.swift`（三指内收捏合状态机，抗三指横扫与 4/5 指误触发）
- `Tests/GlintTests/{GlintConfig,HibernationPolicy,DrawerLinkPolicy,PinchGestureDetector}Tests.swift`

## 验证结论
（待定）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量**：`dev` 子代理在独立隔离沙盒复制树（`scratch/glint_007`）一次性执行 `CLANG_MODULE_CACHE_PATH=/tmp/glint_007_modcache TMPDIR=/tmp swift test --disable-sandbox --scratch-path /tmp/glint_007_spm --package-path /Users/kael/.gemini/antigravity/brain/e5afa107-7b74-4a4c-907b-46c4c2ada8cc/scratch/glint_007`，编译 0 错误 0 警告，`49 tests executed, 0 failures (0 unexpected)`（含既有 24 项 Mode A 测试及新增 25 项 Mode B Core 测试：GlintConfigTests 10、HibernationPolicyTests 5、DrawerLinkPolicyTests 5、PinchGestureDetectorTests 5）。
- **交付**：`merger` 子代理已将原 `Sources/GlintCore/GlintTheme.swift` 备份至 `.drafts/backups/GlintTheme.swift.bak`，并将全部 9 份 `_task_007` 草稿按 SHA-256 校验合入规范路径，`Sources/` 与 `Tests/` 内零草稿及 `.bak` 残留。遵循单测单次执行原则，直接复用 `dev` 沙盒实测证据。
