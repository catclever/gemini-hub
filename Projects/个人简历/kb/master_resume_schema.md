---
title: Master Resume 全量主档案库数据架构规范
description: Phase 1 Master Resume 全量结构化档案库（master/）的数据模型、无Gap主线+副线分层策略、标准标签字典与隐私红线规范
date: '2026-12-30'
domain: architecture
---

# Master Resume 全量主档案库架构规范（Phase 1 唯一事实源）

## 1. 工作区边界与非破坏原则
- 工作目录：`/Users/kael/Library/CloudStorage/OneDrive-个人/Documents/抽屉/个人简历`
- **绝对不移动历史文件**：根目录现有 105 份历史静态文件（`.pptx/.pdf/.doc/.docx/.md/.rar` 及 `离职证明/`）保持原封不动，不进行归档移动；所有新增结构化主数据统一放置在 `master/` 子目录下。
- **隐私红线**：`master/*.yaml` 与 `master/*.md` 严禁明文写入手机号、精确小区楼栋/门牌号、证件编号；对外联系字段使用 `<PRIVATE_PII:*>` 占位符，Phase 2 编译 PDF 时仅从本地忽略的私密覆盖文件动态注入。

## 2. `master/` 文件结构与数据职责
- `master/profile.yaml`：身份基础信息、动态从业年限基线（`2017-04-01`）、隐私分级策略（`public_delivery` / `open_web_portfolio`）、当前锚点（`北京泛钛客科技有限公司 / 高级产品专家`）及 5 套修复错字后的赛道求职陈述语料。
- `master/main_timeline.yaml`：**面向企业审查的无 Gap 连续主事件线**（教育背景 + 7 段连续全职主干：泛钛客 → 时光乐章 → 小盒科技 → 聆心智能 → 力拓飞远 → 欧链科技 → 奇点机智）。
  - 每段经历同时维护 `main_display_period`（对外无 Gap 平滑展示口径）与 `factual_audit_note`（原始离职证明/学信网考证备注）。
  - 每条成就同时提供 `full_narrative`、`standard_bullet`、`compact_bullet` 多字数梯度及标准 `tags`，早期经历另备 `folded_header_only` 单行折叠文本，直接服务 Phase 2 自动收敛一页纸预算。
- `master/side_tracks.yaml`：**副线资产总账**：
  1. `personal_projects`：个人开源与 AI 实验室（GitHub `catclever`：`Descartes`, `psy_chat`, `SPSS_Descartes`, `school_refusal_analyse`；Railway AI 论文阅读器；One-shot 剧本框架；Vector Steering / Flow Matching / Transformer+RNN 前沿实验；以及**按用户要求整合进来的 `URS.AI` 远程独立项目**）。
  2. `external_collaborations`：北京读你心意心理咨询中心（兼职咨询师+产品设计，含完整动力学+后现代临床取向/督导/培训/个人体验记录）、北京中青科教、出版译作《杠杆说服力》《紫色童话》。
  3. `folded_career_assets`：已按要求从主线折叠的 4 段短期/早期经历资产池（探也智能、海尔优家、纸贵科技、脑穿越），保留完整核心资产供特定 JD 按需唤醒。
- `master/credentials_and_works.yaml`：2019 国家法律职业资格证、国家二级心理咨询师、获奖荣誉、8 套 Axure 在线原型 URL、力拓飞远 10 页图文作品集架构索引。
- `master/persona_dna.yaml`：技能树矩阵 + 独特个人特质/怪癖库（含核心标志“会要求开发先给出数据库结构 Schema 的产品经理”）+ 认知/暴论库（9 条首批种子，可持续追加）。
- `master/Master_Resume_Full.md` & `master/reconciliation_checklist.md`：不限页数人类可读总简历 + 6 项历史口径核对清单。

## 3. 统一标准标签字典（供 Phase 2 AI 选材路由使用）
- 技术/AI：`#Agent架构` `#RAG` `#大模型应用` `#大小模型协同` `#数据与评估` `#工程自研` `#NLP与对话系统` `#多模态`
- 行业/场景：`#ToB落地` `#C端增长` `#拟人化与数字人` `#医疗健康` `#法务合规` `#财税金融` `#教育硬件与AI` `#内容中台与推荐` `#社区与社交` `#Web3区块链`
- 方法/壁垒：`#心理学赋能` `#商业增长` `#0到1产品` `#团队管理` `#跨国协作` `#产品哲学`
