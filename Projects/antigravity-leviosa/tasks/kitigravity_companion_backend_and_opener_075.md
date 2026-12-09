---
id: kitigravity_companion_backend_and_opener_075
title: KitiGravity 伴生终端后端引擎与顶栏排他显隐联动
status: completed
completed_at: 2026-12-07T02:56:30.139Z
priority: high
tags:
- feature
- kitty
- worker
- terminal
session: conversation://c2436b92-83b1-4b49-8de3-f39258ed44fd
---

# KitiGravity 伴生终端后端引擎与顶栏排他显隐联动

## 任务目标与背景
实现 KitiGravity 伴生终端后端控制服务（worker/antigravity_kitty_api.js）并升级顶栏 Open in -> Kitty（worker/antigravity_open_project.js & web/project_opener.js）：
1. 基于 Kitty 0.49 kitten @ 远程控制（动态发现 /tmp/mykitty-* Socket，未启动时自动冷启动拉起并注入标签）管理伴生池（--var agy_companion=1 --var agy_project=<key> --var agy_uuid=<uuid>）。
2. 实现节奏 2 按需排他显隐：每次召唤或发送命令时，仅在伴生池内对其他项目的 OS Window 执行 resize-os-window --action=hide，对当前项目执行 --action=show + focus-window 并激活前置，100% 不触碰用户日常主力 Kitty 窗口（同时兼容伴生窗内手动 Cmd+T 新建 Tab 的整窗树识别）。
3. 实现智能宽容路径对齐（已在目标项目根或子目录内则零干扰保留，漂移至项目外则先切回目标根目录）、忙碌状态保护（检测 at_prompt===false 或 in_alternate_screen===true 时自动在伴生窗内裂变新 Tab）、行首 $/% 提示符净化，以及 --stdin --bracketed-paste=enable 默认上膛不回车 vs execute=true 自动回车开跑（含超长脚本 send_chunk 分块支持）。
4. 升级顶栏 Open in -> Kitty 为伴生召唤（按住 Option 点击支持收起/切换隐藏），并在多目录工作区选择子目录时持久化记忆至 localStorage (ag_kitty_dir_pref_v1) 供划词发送复用。
参考知识库：kb/dom-manipulation.md, kb/graveyard/kb-trigger-silent-crash-and-clipping.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 研发自测与验证记录
- **自测脚本与命令**：`node test_kitigravity_075.js` & `node --check worker/antigravity_kitty_api.js worker/antigravity_open_project.js`
- **实测指标**：`18/18 assertions passed, 0 errors, exit code 0`（覆盖伴生池 `agy_companion=1` 树级扫描隔离、非伴生用户主力 Kitty 窗口零触碰保护、节奏 2 跨项目排他 `hide`/`show` 与 `toggle`、`at_prompt`/`in_alternate_screen` 忙碌新开 Tab、智能宽容 CWD 校验与越界自动 `cd`、行首 `$/%` 净化、Base64 `+` 还原及 `send_chunk` 多字节中文分块拼装）。
