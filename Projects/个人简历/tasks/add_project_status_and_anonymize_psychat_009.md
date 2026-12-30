---
id: add_project_status_and_anonymize_psychat_009
title: 新增个人项目状态维度并脱敏 psy_chat 商业授权对象
status: completed
priority: medium
tags:
- side-tracks
- status-dimension
- privacy
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 新增个人项目状态维度并脱敏 psy_chat 商业授权对象

## 变更概述
按用户要求完善个人项目三维度正交标签与 psy_chat 脱敏：1) 对齐赛道分类与公开形态标签名（垂直 AI 应用、远程与合作项目；开源、已商业授权、在线 Demo、未公开）；2) 新增独立项目状态维度 status（持续维护 / 已落地运行 / 实验探索 / 已完结 / 已归档）并在 HTML Studio 卡片展示与编辑表单中同步支持；3) psy_chat 移除具体客户名（情智星球），统一脱敏表述为“已授权两家公司”。

## 验证结论
- 质量与功能验证：`python3 scripts/build_master_viewer.py` 编译通过（exit code 0, phone_leaks=0）；`node --check` 内联 JS 校验通过；Ruby Psych 验证 `COUNT=22` 全部具备 `category`/`type`/`status` 且 `side_tracks.yaml` 与 `Master_Resume_Viewer.html` 中均零残留具体客户名。
- 交付与环境流向：更新 `master/side_tracks.yaml` 与 `scripts/build_master_viewer.py`，重建 `master/Master_Resume_Viewer.html` 并重启本地服务 `studio`（`http://127.0.0.1:8765/`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 补充修复（服务重启孤儿进程占端口问题）
- 根因：旧版 `build_master_viewer.py --serve` 未注册 `SIGTERM`/`SIGHUP` 退出钩子，导致此前 `env_control(restart)` 时旧进程残留占据 `127.0.0.1:8765`，新进程报 `OSError: [Errno 48] Address already in use` 退出，页面仍由旧进程响应旧 JS 模板。
- 修复：在 `scripts/build_master_viewer.py` 的 `serve_studio()` 中新增 `allow_reuse_address = True` 及 `SIGTERM`/`SIGHUP` 信号捕获优雅退出；已清理残留旧进程并重启 `studio`，`env_logs` 实测确认输出 `[OK] Master Resume Studio live server running at http://127.0.0.1:8765/`。
