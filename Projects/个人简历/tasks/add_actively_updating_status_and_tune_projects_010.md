---
id: add_actively_updating_status_and_tune_projects_010
title: 新增积极更新状态并调整 Huntun 与 SPSS 项目状态
status: completed
priority: low
tags:
- status-dimension
- side-tracks
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 新增积极更新状态并调整 Huntun 与 SPSS 项目状态

## 变更概述
新增个人项目状态枚举 actively_updating（积极更新，强调色与持续维护视觉区分），同步将 Hriest & Huntun 状态调整为 active（持续维护）、SPSS_Descartes 调整为 completed（已完结），重建 Master_Resume_Viewer.html 并重启 studio 服务。

## 验证结论
- 质量与功能验证：`python3 scripts/build_master_viewer.py` 编译通过（exit code 0, phone_leaks=0）；`node --check` 内联 JS 校验通过；Ruby Psych 断言 `hriest_huntun=active, spss_descartes=completed` 且 `actively_updating` 已注入页面下拉与徽章映射。
- 交付与环境流向：更新 `master/side_tracks.yaml`、`scripts/build_master_viewer.py`，重建 `master/Master_Resume_Viewer.html` 并重启 `studio`（`http://127.0.0.1:8765/`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 补充变更（暂停更新状态 & 服务重启加固）
- 在 `scripts/build_master_viewer.py` 的 `PROJECT_STATUS_META` 与编辑下拉 `statusSel` 中新增 `paused`（`暂停更新`，`badge-neutral`）。
- 在 `master/side_tracks.yaml` 中将 `proj_agy_disciple`（`agy-disciple`）与 `proj_spss_descartes`（`SPSS_Descartes`）的状态均更新为 `paused`（`暂停更新`）；`proj_hriest_huntun`（`Hriest & Huntun`）保持 `active`（`持续维护`）。
- 清理端口 8765 残留进程并将 `env-manager` 中 `studio` 启动命令升级为 `lsof -ti tcp:8765 | xargs kill 2>/dev/null || true; sleep 0.3; exec python3 scripts/build_master_viewer.py --serve --port 8765`，根治 Zellij 重启偶发 `Errno 48`。
- 验证证据：`python3 scripts/build_master_viewer.py` 输出 `259.0 KB | projects=22, phone_leaks=0`；`node -e` 语法与状态校验返回 `VERIFY_OK { scripts: 2, huntun: 'active', agy_disciple: 'paused', spss: 'paused' }`。
