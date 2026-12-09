---
id: ai_zoo_modelscope_assets_and_nesting_audit_017
title: 接入 AI_ZOO 下 ModelScope、轻量资产总览及路径嵌套异常自检
status: completed
priority: medium
tags:
- hf-model-manager
- ai-zoo
- modelscope
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

# 接入 AI_ZOO 下 ModelScope、轻量资产总览及路径嵌套异常自检

## 任务目标与背景
Priority 2：接入 AI_ZOO 下 ModelScope、轻量资产目录与路径嵌套异常自检（接续 Task 016 合并后执行）：
1. ConfigModel 扩展可选配置项（mac_ai_zoo_path、pve_modelscope_path、pve_assets_path，默认基于 mac_path/pve_path 父目录自动推导，兼容现有 config.json）。
2. 新增 ModelScope 生态 Tab（扫描 modelscope/models/<org>/<repo> 与 modelscope/datasets/<org>/<repo>，识别 ._____temp/.lock 残留），解耦 `--` 命名约束并支持 Mac ↔ PVE 迁移与删除。
3. 纳入 u2net/、keras/、nltk_data/ 等轻量模型资产目录到总览与统计面板，支持体积展示与归档/清理。
4. 增加路径误嵌套与临时目录异常自检（ai-models/ai-models/、HF/HF/、hub/hub/、._____temp 等），在界面展示告警提示。
严禁接入 ~/workbench 或新增持久化错误日志面板。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证 (单测单次执行 + 只读实盘扫描)**:
   - 草稿单测命令: `/Users/kael/Library/Services/hf-model-manager/.venv/bin/python /Users/kael/.gemini/antigravity/brain/03b1e399-2345-417f-b104-3312b1fe3a82/test_task_017.py` -> `Ran 7 tests in 0.103s, OK`（7 passed, 0 failed；覆盖 `_resolve_ai_zoo_roots`、ModelScope 扫描与双向迁移/取消、轻量资产扫描与操作、路径嵌套与 `._____temp` 自检与清理、`storage_stats`/`counts` 聚合、`node --check` 与 HTML 标签平衡校验）。
   - 合并后编译门禁 (`[POST_MERGE_TEST_REQUIRED]`): `/Users/kael/Library/Services/hf-model-manager/.venv/bin/python -m py_compile /Users/kael/Library/Services/hf-model-manager/main.py` -> Exit code `0`。
   - 只读实盘端到端核验 (`/Users/kael/.gemini/antigravity/brain/7df04cd0-5a45-463f-9d23-9f5f623bff7c/scratch/verify_live_scan.py`) -> Exit code `0`：确认 `models--google--gemma-4-E2B-it` (`12 KB`)、`models--decoderesearch--gemma-4-saes` (`16 KB`)、`models--Qwen--Qwen2.5-7B` (`10.97 MB`) 均准确识别为 `无权重空壳`；`models--google--owlvit-base-patch32` (`10.93 MB`) 识别为 `稀疏未落盘`；`models--Qwen--SAE-Res-Qwen3-8B-Base-W64K-L0_50` 计入 3 个外部共享 Blob 恢复为 `12.78 GB` 且检出重复 `.incomplete`；实盘检出 `HF/hub/blobs/` (`6.00 GB`, 3 active)、`HF/datasets/` (`3.24 GB`, 22 items)、`xet/` (`5.73 MB`)、`modules/` (`628 KB`)、`modelscope/datasets/catclever/emb_npy` (`8.85 GB`)、`u2net` (`167.85 MB`)、`keras` (`4 KB`) 及 3 项临时目录异常 (`datasets/._____temp` `328.00 MB` 等)，且无重复计数。
2. **交付与合并追踪**:
   - 已备份至 `/Users/kael/Library/Services/hf-model-manager/main.py.bak.pre_017` 和 `/Users/kael/Library/Services/hf-model-manager/static/index.html.bak.pre_017`。
   - 已合并更新 `/Users/kael/Library/Services/hf-model-manager/main.py`（SHA-256 `0016322c4a69ee336892965a70d201093f1663a3dddf841e1b7a970c62af7986`）与 `/Users/kael/Library/Services/hf-model-manager/static/index.html`（SHA-256 `2aea56376f330178c5aaa1f403c8a1cb460354d76a0371af1908eec870730485`），`cmp -s` 逐字节校验一致，草稿已删除。
