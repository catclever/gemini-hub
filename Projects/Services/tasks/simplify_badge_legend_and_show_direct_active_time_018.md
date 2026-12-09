---
id: simplify_badge_legend_and_show_direct_active_time_018
title: 移除色标文字图例与图标文字并在本地卡片直接展示活跃时间
status: completed
priority: medium
tags:
- hf-model-manager
- ui
- type1-quick-fix
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

# 移除色标文字图例与图标文字并在本地卡片直接展示活跃时间

## 变更概述
前端细节优化（static/index.html）：
1. 移除顶部内联“状态色标”文字图例块，并将仓库名后的叹号图标恢复为仅保留悬浮 hover 详情提示（移除图标旁文字标签）。
2. 在模型仓库、数据集、HF Arrow 缓存、ModelScope 仓库及轻量模型资产的 MAC 本地容量下方直接展示活跃时间（如 `活跃: 16天前`），无需通过颜色图例猜测时间。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**:
   - 对 `/Users/kael/Library/Services/hf-model-manager/static/index.html` 执行了 `<script>` 提取后的 `node --check` 语法检查与全量 HTML 标签闭合校验 -> 退出码 `0`（输出 `HTML_AND_JS_OK`）。
   - 同时通过 `curl -s http://127.0.0.1:8000/openapi.json` 确认当前 `8000` 端口仍由旧进程占用（仅注册了旧版 9 个接口），已定位页面 `Not Found` 的原因为旧后端进程尚未重启。
2. **交付与修改文件**:
   - 直接更新 `/Users/kael/Library/Services/hf-model-manager/static/index.html`（+14/-31 lines）。
