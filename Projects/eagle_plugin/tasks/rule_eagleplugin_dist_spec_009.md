---
id: rule_eagleplugin_dist_spec_009
title: 确立项目铁律与标准 .eagleplugin 打包知识规范
status: completed
priority: medium
tags:
- iron-rules
- spec
- packaging
- eagleplugin
session: 8f743434-4a3d-4538-99cc-84510802c6b6
---

## 任务目标
确立 Eagle 插件标准化交付铁律：以后本项目产出的所有插件交付物中，必须包含标准生产级的 `.eagleplugin` 正式安装包，严禁仅交付未打包的本地文件夹，杜绝因本地项目导入引发的冷启动丢失、菜单重复挂载及调试控制台误弹等问题。

## 核心实现
1. **项目铁律归档 (`~/.gemini/Projects/eagle_plugin/IRON_RULES.md`)**：
   - `[Global]`: 写入「Mandatory .eagleplugin Dist Rule」，明确所有插件必须具备标准打包能力与输出规范；
   - `[Main Agent]`: 设立「DoD Packaging Gatekeeper」，验收交付前必须核验 `.eagleplugin` 产物与测试状态；
   - `[Dev Agent]`: 强制要求编写零依赖 `scripts/pack.js`、`npm run pack` 及配套结构完整性自动化测试 `tests/pack.test.js`。
2. **知识库标准规范沉淀 (`kb/eagle_dist_eagleplugin.md`)**：
   - 沉淀《Eagle 插件标准 Dist 产物与 .eagleplugin 打包规范》；
   - 明确 `manifest.json` 元数据、`logo.png` 图标强制冷启动校验、白名单/黑名单排除机制、Node 原生 zero-dependency PKZIP 打包标准。

## 验证结论（双轨验收）
1. **质量验证 (Quality Verification)**：
   - 铁律文档已核实格式与分工：`~/.gemini/Projects/eagle_plugin/IRON_RULES.md`
   - 知识库索引与卡片已入库：`kb/eagle_dist_eagleplugin.md`，并通过 `kb_read` 校验无误。
2. **交付追溯 (Delivery Trace)**：
   - 铁律规则与知识卡片即刻生效，作为后续一切插件开发的基线准则。
