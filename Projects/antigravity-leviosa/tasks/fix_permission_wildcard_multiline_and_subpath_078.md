---
id: fix_permission_wildcard_multiline_and_subpath_078
title: 修复项目权限通配符多行命令匹配与域名/目录子路径兼容问题
status: completed
priority: medium
tags:
- permissions
- wildcard
- bugfix
session: 86690a80-ace4-4152-8cb5-e2484f01d735
---

# 修复项目权限通配符多行命令匹配与域名/目录子路径兼容问题

## 变更概述
修复 `web/project_permissions.js` 中 `globToRegExp` 与 `matchGrantPattern` 的两项通配符（`*`）边界问题：
1. **多行命令通配匹配**：`globToRegExp` 正则标志由 `'i'` 升级为 `'is'`（开启 `dotAll`），使 `python3 *`、`git commit *` 等含 `*` 规则能够正确匹配包含换行符（`\n`）的多行命令，同时保持命令末尾边界不放宽（防止 `rm *.tmp` 误放行拼接命令）。
2. **域名与目录通配子路径兼容**：
   - 文件/目录规则（`read_file` / `write_file`）：含 `*` 时支持可选子路径边界 `(?:\/.*)?`，使 `/Projects/*/src` 无需手写末尾 `/*` 即可自动涵盖 `/Projects/app/src/index.js`，同时严格隔离 `/Projects/app/src2/...`。
   - 网络域名/路径规则（`read_url` / `execute_url` / `download_url`）：拆分校验协议、Host 与 Path，使 `*.github.com`、`http://localhost:*`、`https://*.github.com/orgs/my-org` 无需手写末尾 `/*` 即可涵盖子路径与查询参数 `(?:[/?#].*)?`，并阻断 `https://evil.com/api.github.com` 路径伪造绕过。

## 验证结论
1. **质量验证（语法检查 + 20 组边界单测 + CDP 实时热重载验证）**：
   - 执行 `node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js`，退出码 `0`。
   - 执行 `node scratch/test_wildcard_matching.mjs` 覆盖多行命令、命令注入阻断、域名子路径兼容、跨协议降级阻断、Host 路径伪造阻断、目录中间通配子路径兼容共 20 组断言，输出 `ALL 20/20 WILDCARD CASES PASSED!`。
   - 通过 `debug_probe.js` 连接线上运行实例 `[CDP:9222]` 热重载 `project_permissions.js` 并调用 `initProjectPermissions()`，实测线上运行时返回 `{"multilineCmd":true,"domainSubpath":true,"dirSubpath":true}`。
2. **交付追溯**：
   - 运行态工作区已落盘生效：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js`（`globToRegExp` / `matchGrantPattern`），并通过 TaiChi 本地网关（`127.0.0.1:9216`）热更新至当前 Antigravity 实例（版本库工作区按规范保持未触碰）。
