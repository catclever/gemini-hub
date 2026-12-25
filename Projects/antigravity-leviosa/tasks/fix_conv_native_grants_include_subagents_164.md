---
id: fix_conv_native_grants_include_subagents_164
title: 修复会话原生审批历史聚合漏扫子代理轨迹 Bug
status: in_review
priority: high
tags:
- bugfix
- permissions
- subagent
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 修复会话原生审批历史聚合漏扫子代理轨迹 Bug

## 任务目标与背景
修复 `web/project_permissions.js` 会话原生审批历史漏扫子代理轨迹的 Bug：让 `fetchNativeConversationGrants()` 聚合主会话 `rootCascadeId` 及其所有子代理（`rootConversationId === rootCascadeId` / `parentConversationId === rootCascadeId`，支持多层递归）的 `permissionGrants`，改用包含主会话与所有子代理 `id:stepCount` 的联合缓存签名，并在 `store.subscribe` 同步校验联合签名，解决子代理中 `scope=2` / `scope=1` 审批未统计与漏刷新的问题。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（单测单次执行）**：
  - `dev` 沙箱单测：`node --check web/project_permissions_task_164.js && node --test web/test_project_permissions_task_164.js` → **6/6 pass, 0 fail**（`81.97ms`）。
  - 合并后语法检查：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js` → exit `0`。
  - Live CDP 重载实测（`Cartridge Slot 2` `705a9043-63f8-4e5f-8c90-5cd9c2329172`）：`treeCount: 10`, `subagentCount: 9`, **`sessionCount: 6`**, **`onceCount: 9`**, **`entriesCount: 13`**；全部 6 条 `scope=2` 规则（含 `world_constraint_concise_bipolar_and_ism_findings.md`、`book_activator_stage2_l18_20_22_and_ism_findings.md`、`book_activator_055_final_l1_l2_signoff.md`、`chat_decode_ema_drift_in_book_activator.md`、`k32_s2a_cog_mid_config.json`、`book_activator_steer.py`）均已正确聚合呈现。
- **交付追踪**：
  - 备份：[project_permissions.bak.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.bak.js)（7,524 行，sha256 `b3532903358b0f58acdbfac1cc63df4ea6569d52216b512b3288afcb4370907f`）。
  - 已合并至：[project_permissions.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js)（7,635 行，sha256 `fe8f0f01427e6c80b52cc53fced2813b63cb93d16b442c88d34cb7f631866001`）。
  - 草稿文件 `web/project_permissions_task_164.js` 与 `web/test_project_permissions_task_164.js` 待验收后清理。
