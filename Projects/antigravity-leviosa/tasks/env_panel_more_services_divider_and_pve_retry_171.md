---
id: env_panel_more_services_divider_and_pve_retry_171
title: envctl PVE 重试与 env_panel 更多服务/分割线/抽屉红标优化
status: completed
priority: medium
tags:
- envctl
- env_panel
- ux
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# envctl PVE 重试与 env_panel 更多服务/分割线/抽屉红标优化

## 变更概述
1) envctl.py：list_pve_zellij_sessions() 增加一次快速重试（间隔 0.3s）降低 PVE 瞬时超时误报红标；2) env_panel.js：抽屉标题改名「更多服务」并在存在错误服务时展示红点数量；3) 「当前」tab 主列表按运行中 / 已注册分割线展示（无运行中时不显示分割线）；4) 「更多服务」抽屉在「当前」tab 下展示其他项目全部服务（不区分是否运行），在「全部」tab 下保留原逻辑（仅未运行且未置顶）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `envctl.py` 沙箱单测：`python3 -m py_compile scratch/envctl.py && python3 -m unittest discover -s scratch -p "test_envctl.py" -v` → **10/10 OK**（`0.068s`，新增 `test_list_pve_zellij_sessions_retries_once_on_transient_error` 覆盖超时重试成功与连续失败返回错误）。
  - `envctl.py` 实时验证：`pve_reachable= True`，正确返回 5 个服务状态。
  - `env_panel.js` 语法检查与分区单测：`node --check` 退出码 `0`；`partitionServicesForView` 5/5 断言通过（`PARTITION_TESTS_OK (5/5)`，覆盖 `current` 分割、`current` 仅已注册、`current` 空项目、`all` 保留原逻辑及搜索过滤）。
- **交付追踪**：
  - 已更新：[envctl.py](file:///Users/kael/.gemini/config/scripts/envctl.py)（保留 `+x` 权限）
  - 已更新：[env_panel.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js)
  - 同步更新单测：[test_envctl.py](file:///Users/kael/.gemini/antigravity/brain/41f5e0d6-5517-4fcd-8131-f43c09c8fa8b/scratch/test_envctl.py)
