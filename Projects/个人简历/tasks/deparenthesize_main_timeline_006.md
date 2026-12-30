---
id: deparenthesize_main_timeline_006
title: 主线 6 家公司文案无损去括号流畅润色
status: completed
priority: medium
tags:
- prose-polish
- style-rule
- main-timeline
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 主线 6 家公司文案无损去括号流畅润色

## 任务目标与背景
对主事件线 6 家历史公司（除泛钛客外）共 42 个项目的 title、full_narrative、standard_bullet、compact_bullet 做无损「去括号化流畅润色」，消除多余解释性括号与打断阅读节奏的“括号叠罗汉”，同时将“克制使用括号、拒绝解释腔”沉淀为简历写作铁律写入知识库，重编 Master_Resume_Viewer.html 并重启本地 studio 服务。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - `python3 scripts/build_master_viewer.py` 编译通过（`exit code 0`, `phone_leaks=0`, 产出 `237.7 KB`）。
  - Ruby Psych 括号定量核查：`master/main_timeline.yaml` 全文括号从 **145 处降至 37 处**（仅保留未动的教育/泛钛客与公司别名）；6 家润色公司全部 42 个项目的正文与标题合计仅剩 **1 处** 必要域名括号（`FlyAI（flyai.com）`），实现无损去括号。
- **交付与环境流向**：
  - 已更新 `master/main_timeline.yaml`，重建 `master/Master_Resume_Viewer.html` 并重启本地服务 `studio`（`http://127.0.0.1:8765/`）。
  - 已将“克制使用括号、拒绝解释腔”沉淀至知识库 `kb/resume_writing_style_rules.md`；并单独新建 `backlog` 任务 `enrich_personal_opensource_projects_005`（未绑定 session）用于后续盘点扩充个人开源项目库。
