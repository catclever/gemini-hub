---
id: hf_shared_blobs_refcount_and_aux_cache_mgmt_016
title: 补全 HF/hub/blobs 共享引用清理统计与 HF/datasets/xet/modules 辅助缓存管理
status: completed
priority: high
tags:
- hf-model-manager
- hf-cache
- shared-blobs
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

# 补全 HF/hub/blobs 共享引用清理统计与 HF/datasets/xet/modules 辅助缓存管理

## 任务目标与背景
Priority 1：补全 HF 缓存内部共享 Blob 与辅助缓存管理（接续 Task 015 合并后执行）：
1. HF/hub/blobs/ 共享 Blob 引用计数清理与统计：在 delete_local 与 move_to_pve 删本地目录时记录曾引用的共享 blob；删除仓库后双向校验（清理 .refs 记录 + 扫描 hub/models--* 与 hub/datasets--* 全部存活软链接），仅当零引用时安全删除实体 blob、.refs 与 .lock；统计面板单列共享 Blob 池与孤立共享 Blob，支持一键清理孤立共享 Blob。
2. HF/datasets/（Arrow 缓存与 downloads/）及 HF/xet/、HF/modules/、HF/offload_cache/ 纳入扫描、统计展示、Mac↔PVE 归档（Arrow 缓存）与安全清理入口。
严禁接入 ~/workbench 或新增持久化错误日志面板。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证 (单测单次执行)**:
   - 命令: `/Users/kael/Library/Services/hf-model-manager/.venv/bin/python /Users/kael/.gemini/antigravity/brain/67b0d73b-e024-4e18-8170-88781d450f59/test_task_016.py`
   - 实测结果: `Ran 9 tests in 0.317s, OK`（9 passed, 0 failed；覆盖双向校验共享 Blob GC、多仓共享保护、孤立清理、`HF/datasets/` Arrow 缓存扫描与迁移/取消、`xet_logs`/`modules`/`offload_cache`/`datasets_locks` 清理、`storage_stats` 无重复计数以及 `node --check` 前端 JS/HTML 校验）。
2. **交付与合并追踪**:
   - 已备份至 `/Users/kael/Library/Services/hf-model-manager/main.py.bak.pre_016` 和 `/Users/kael/Library/Services/hf-model-manager/static/index.html.bak.pre_016`。
   - 已合并更新 `/Users/kael/Library/Services/hf-model-manager/main.py`（SHA-256 `2a4725e8dd7dff7b675e8f302bf6cfcbe8d2ea0468cc309119bbb76881e37339`）与 `/Users/kael/Library/Services/hf-model-manager/static/index.html`（SHA-256 `98aa4601c068a17885381a3df76fa5182f4cafe36380555f323ba4d878cf43a0`），`cmp -s` 逐字节校验一致，草稿已删除。
