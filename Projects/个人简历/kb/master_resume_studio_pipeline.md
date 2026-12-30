---
title: Master Resume Studio 编译与编辑架构规范
description: Master Resume Studio 编译与双持久化编辑流水线规范：纯 YAML 事实源 + refs 外链 + scripts/build_master_viewer.py
  零依赖编译/本地服务 + 按需只读 MD 快照导出
date: '2026-12-30'
domain: architecture
---

# Master Resume Studio（YAML 唯一事实源 -> 交互式 HTML 编辑器 + MD 只读快照）

## 1. 数据流与单向编译原则
- **唯一事实源**：仅维护 `master/` 下的 5 份精炼 YAML 文件（`profile.yaml`、`main_timeline.yaml`、`side_tracks.yaml`、`credentials_and_works.yaml`、`persona_dna.yaml`），不维护静态 Markdown 源文件，也不设长文笔记目录；深度延伸统一通过 `refs: [{label, url}]` 外链引用（如 GitHub 仓库、原型链接、在线 Demo）。
- **单向渲染与双模式持久化**：由零依赖脚本 `scripts/build_master_viewer.py`（`PyYAML` 优先，无安装时自动回退至 macOS 内置 `ruby --disable-gems -EUTF-8:UTF-8 -ryaml -rjson` 实现纯 UTF-8 双向解析与序列化）编译生成单文件离线交互页面 `master/Master_Resume_Viewer.html`。
  - **离线静态模式（`file://` 直接双击打开）**：支持全部筛选、全版本对比（`full_narrative` / `standard_bullet` / `compact_bullet` / `folded_header_only` + 自定义 `extra_versions`）、浏览器内编辑（`localStorage` 暂存 + 单文件 YAML/JSON 导出）与一键导出完整只读 MD 快照。
  - **本地实时编辑模式（`python3 scripts/build_master_viewer.py --serve`，默认 `http://127.0.0.1:8765`）**：点击保存经 `POST /api/save` 执行隐私手机号红线检查、Schema 校验、保留 `profile.yaml` 私密占位字段、Ruby UTF-8 往返校验后原子写回 `master/*.yaml` 并自动重建 `master/Master_Resume_Viewer.html`。
- **只读 MD 快照（供 AI 分析）**：通过 HTML 顶部「导出 MD 快照 / 复制 MD」或 `--export-md <path>` 临时生成，头部强制声明只读快照，不作为源文档维护。

## 2. 常用运维命令
- 启动实时编辑服务：`python3 scripts/build_master_viewer.py --serve`
- 重新编译静态 HTML：`python3 scripts/build_master_viewer.py`
- 语法与隐私体检：`python3 scripts/build_master_viewer.py --check-only`
- 导出只读 MD 快照：`python3 scripts/build_master_viewer.py --export-md <path>`
