---
id: build_master_html_viewer_002
title: 构建 YAML 驱动的 Master Resume 交互式 HTML 查看器
status: in_review
priority: high
tags:
- html-viewer
- compiler
- master-resume
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 构建 YAML 驱动的 Master Resume 交互式 HTML 查看器

## 任务目标与背景
按用户决定将 Master Resume 人类可读视图从静态 MD 升级为单一数据流驱动的交互式 HTML 查看器（master/Master_Resume_Viewer.html）：1) 移除静态 Master_Resume_Full.md，保留 master/*.yaml 为唯一精炼事实源，所有深度引用统一采用外部链接 refs（如 GitHub 仓库/原型外链）；2) 编写零依赖编译脚本 scripts/build_master_viewer.py，自动校验 5 份 YAML 语法并编译生成单文件交互式 HTML 查看器（支持多维标签筛选、主线/副线/折叠池/灵魂DNA/资质分区切换、字数压缩档位预览、关键词实时检索与明暗配色）；3) 更新 README 与知识库架构规范。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 需求升级（2026-12-30）
用户进一步确认 HTML 不止是只读查看器，需升级为 **Master Resume Studio（交互式编辑 + 多版本对比 + 按需 MD 快照导出）**：
1. 每个项目/成就支持「全版本对比」与新增自定义口径版本（`extra_versions`）；
2. HTML 内支持直接编辑与新增（成就、个人项目、暴论、怪癖与 `refs` 外链），同时提供零依赖 `--serve` 本地伴生保存模式（一键直写并校验 `master/*.yaml` + 同步刷新静态 HTML）及离线 `file://` 模式（`localStorage` 暂存 + YAML 下载）；
3. 顶部提供一键「导出完整 MD 快照 / 复制给 AI」功能（只作为临时只读快照，彻底告别维护静态 MD 源文件）。

## 验证结论
- **质量与功能验证（复用 dev 沙箱唯一单测证据）**：
  - `python3 /Users/kael/.gemini/antigravity/brain/1e6f7221-c919-4946-9857-3393a9d537d6/scratch/verify_studio.py`：**99/99 断言全部通过（exit code 0）**。
  - 覆盖范围：`--check-only` 5 份 YAML 校验（`phone_leaks=0`）、静态 HTML 编译（224.6 KB 零 CDN 依赖）、内联 JS `node --check` 语法零报错、`--export-md` 只读快照（51.3 KB，含全版本与 8 个 Axure/refs 外链）、Ruby Psych UTF-8 双向写回往返校验（含新增 `extra_versions` 与暴论、保留 `profile.yaml` 私密占位字段、拦截明文 11 位手机号）。
- **交付与环境流向**：
  - 编译与服务脚本：`scripts/build_master_viewer.py`（SHA-256 `7f000824...`）
  - 交互式查看/编辑页面：`master/Master_Resume_Viewer.html`（SHA-256 `211cc4c5...`）
  - 已删除过时静态 `master/Master_Resume_Full.md`，同步更新 `master/README.md` 与知识库 `kb/master_resume_studio_pipeline.md`。待用户实机打开验视觉与交互后闭环。

## 服务注册
- 已通过 `env-manager` 注册本地服务 `studio`（`Resume Studio 编辑服务`），命令：`python3 scripts/build_master_viewer.py --serve --port 8765`，地址：`http://127.0.0.1:8765/`，分组：`preview`。
