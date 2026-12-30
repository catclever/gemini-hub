---
id: enrich_personal_opensource_projects_005
title: 全量盘点并扩充个人开源项目库至 side_tracks.yaml
status: completed
priority: high
tags:
- personal-projects
- open-source
- github
- side-tracks
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 全量盘点并扩充个人开源项目库至 side_tracks.yaml

## 任务目标与背景
当前 master/side_tracks.yaml 中的 personal_projects 仅来源于旧静态简历里手工提及的少量条目（如 Descartes、psy_chat、SPSS_Descartes、school_refusal_analyse、Railway 论文阅读器等），远未覆盖用户实际拥有的大量开源与自研项目。后续执行时需：1) 全量盘点用户 GitHub（catclever/*）公开/精选仓库及本地/PVE 沉淀的代表性自研项目（如 Agent 框架、AI 工具链、桌面/Web 产品等）；2) 按技术深度、商业/开源影响力与简历叙事价值筛选分层；3) 为每个精选项目补齐结构化字段（name、type、url、summary、one_line_display、核心架构亮点、tags、refs），无损合入 master/side_tracks.yaml 并重新编译 Master_Resume_Viewer.html。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（复用 dev 沙箱唯一单测证据）**：
  - `ruby --disable-gems -EUTF-8:UTF-8 -ryaml` 校验 `master/side_tracks_task_opensource.yaml` 通过（`exit code 0`），`personal_projects=25`（覆盖 31 个唯一 GitHub 仓库链接，39 个原创公开仓 100% 盘点归因：30 入选 + 9 噪声/空仓/管道仓显式剔除），`external_collaborations=3` 与 `folded_career_assets=4` 保持 7,591 字节 100% 一致。
  - `python3 scripts/build_master_viewer.py --master-dir /tmp/test_master_os --output /tmp/test_master_os_viewer.html` 实测通过（`exit code 0`, `phone_leaks=0`, `private_ip_leaks=0`, `hw_spec_leaks=0`, `PARENS_DISPLAY_FIELDS=0`, `INVALID_TAGS=[]`）。
- **交付与环境流向**：
  - 已通过 `merger` 将草稿合入 `master/side_tracks.yaml`（33,160 bytes, SHA-256 `db90c784...`，备份至 `/tmp/side_tracks_pre_opensource.bak.yaml`），重建 `master/Master_Resume_Viewer.html` 并重启本地服务 `studio`（`http://127.0.0.1:8765/`）。
