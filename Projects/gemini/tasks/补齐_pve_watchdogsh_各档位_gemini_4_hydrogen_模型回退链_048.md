---
id: 补齐_pve_watchdogsh_各档位_gemini_4_hydrogen_模型回退链_048
title: 补齐 pve_watchdog.sh 各档位 gemini-4-hydrogen-* 模型回退链
status: completed
priority: medium
tags: []
session: conversation://2eda3cfc-f63b-4da4-886b-d60832d89c65
---

# 补齐 pve_watchdog.sh 各档位 gemini-4-hydrogen-* 模型回退链

## 任务目标与背景
在 ~/.gemini/config/scripts/pve_watchdog.sh 中为 pro/ops/dev 三档补齐 gemini-4-hydrogen-{xhigh,high,medium,low} 模型 fallback 链（对齐 colab_cli_mcp.py TIER_MODEL_MAP），解决当前 PVE 激活账号仅开放 Hydrogen 系列时 ops/pro 回退失败的问题。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - 更新 `~/.gemini/config/scripts/pve_watchdog.sh` 第 57–74 行：为 `pro` 补入 `gemini-4-hydrogen-xhigh`/`gemini-4-hydrogen-high`，为 `ops` 补入 `gemini-4-hydrogen-medium`/`gemini-4-hydrogen-low`/`gemini-4-hydrogen-high`，为 `dev` 补入 `gemini-4-hydrogen-medium` 回退链。
   - 执行 `bash -n ~/.gemini/config/scripts/pve_watchdog.sh` 返回 `SYNTAX_OK`（退出码 `0`）。
   - 对接 PVE `fora.igrice865@gmail.com` 当前 `agy models` 列表实测解析结果：`tier=dev -> gemini-4-hydrogen-high`，`tier=ops -> gemini-4-hydrogen-medium`，`tier=pro -> gemini-4-hydrogen-xhigh`。
2. **交付追踪**：
   - `~/.gemini/config/scripts/pve_watchdog.sh` 已落盘修改（因 `config/scripts/` 不在工作区 git 跟踪目录或未提交，尚未执行 git 提交）。
