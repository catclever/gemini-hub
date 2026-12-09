---
id: document_v2_4_card_forging_mechanism_027
title: 编写 Cartridge v2.4 制卡机制全景白皮书（kb + FORGING.md）并重写 README 与 Playbook
status: completed
priority: high
tags:
- documentation
- kb
- v2.4
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 任务目标与范围调整（2026-12-06 用户确认）

基于重构定型后的 v2.4 模块化目录结构，构建 Cartridge **卡带制卡侧**文档体系：
1. **集中式知识库**：录入 `kb/card_forging_mechanism_v2_4.md` 与刷新 `kb/playbook.md`。
2. **源码仓文档**：在源码仓根目录新增独立制卡白皮书 `FORGING.md`，并重写根 `README.md`（清除 v2.0 已删脚本与禁用的 `4bit` 示例）。

## 严格边界约束（用户明确指令）
- **机身部分暂不写文档**：`Gearbox v2`、`Afterglow` 等对话器机身部分**暂不写入新文档**（仅保留代码层面的重构整理，因用户后续还要继续升级机身）；文档中仅在架构边界处一句话点明“机身另行维护”即可，不展开任何机身设计或操作细节。
- **槽 3 `Attitude` 预留占位**：文档中必须明确为 **第 3 槽 `Attitude`（条件价值态度）** 预留独立章节与架构接口位（说明 `BaseAttitudeAssembler` 插件槽、`manifest["attitude"]` 与条件突触先导底座），明确标注其制卡细节留待 `#023`（`attitude_data_route2_worldview_question_bank_023`）继续讨论定型。
- **重点写透已定型部分**：槽 1（`Style`）、槽 2（`Cognition`）、槽 4（`Concepts v2` 两阶段解耦炼囊 + `CapsuleDataLinter`）、`forge.py` 统一总控、`_work/` 缓存与出厂门禁，以及新重构后的代码目录结构。

## 验证结论
- **文档产出与边界核验**：
  - 集中式知识库：通过 `knowledge-manager` MCP 录入 [card_forging_mechanism_v2_4.md](kb/card_forging_mechanism_v2_4.md) 并刷新 [playbook.md](kb/playbook.md)；
  - 源码仓文档：新增根目录制卡白皮书 `FORGING.md` 并重写过期 `README.md`（均基于 `#026` 重构后的真实文件、CLI 参数与默认配置逐项核对）；
  - 严格遵守边界指令：机身部分（`Gearbox v2` / `Afterglow`）不写入制卡文档（仅作职责边界注明）；第 3 槽 `Attitude` 已专门预留架构/数据接口节区并指向 `#023`；无任何已删除 v2.0 脚本或禁用 `4bit` 命令残留。
