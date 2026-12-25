---
id: themes_yml_text_note_format_088
title: 升级 themes.yml 为扁平 text + 可选 note 格式并接入 Theme 与 Voice
status: completed
priority: low
tags:
- ai
- themes
- ruby
session: conversation://4918d3a5-2cfb-4019-a8c1-61427267ae8e
---

# 升级 themes.yml 为扁平 text + 可选 note 格式并接入 Theme 与 Voice

## 变更概述
将 `ai/data/themes.yml` 升级为扁平免分组的 `text` + 选填 `note`（潜台词/原因注脚）结构，收录原有 10 句及新增第 11 句（运转与输出效率），并在 `Theme` / `ThemeManager` / `LLMNeutralVoice` 中打通 `note` 字段（仅注入 `Voice` 约束回响方向，`Judge` 仍专注 `text` 共鸣，完全向下兼容纯字符串条目）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- 质量与功能验证：`cd /root/Projects/psy_garden/ai && bundle exec ruby test/test_experiment_cabin.rb` → **`12 runs, 150 assertions, 0 failures, 0 errors, 0 skips` (0.79s)**（覆盖 `themes.yml` 11 句加载、`note` 选填与纯字符串兼容、`LLMNeutralVoice` 仅在 `note` 非空时注入 `[THEME_NOTE]`）。
- 交付流向：已通过 Mutagen 同步至 PVE（涉及 `ai/data/themes.yml`、`ai/lib/soul_garden/theme_manager.rb`、`ai/lib/soul_garden/voice.rb`、`ai/test/test_experiment_cabin.rb`）。
