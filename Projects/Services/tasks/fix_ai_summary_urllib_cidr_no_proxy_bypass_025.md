---
id: fix_ai_summary_urllib_cidr_no_proxy_bypass_025
title: Bypass HTTP proxy for private IPs and CIDR no_proxy entries in generate_ai_summary
status: completed
priority: high
tags:
- bugfix
- backend
- network
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

## 背景与问题
由于运行进程环境中存在 `http_proxy=http://127.0.0.1:7898` 与含 CIDR 网段（`172.16.0.0/12`、`100.64.0.0/10` 等）的 `no_proxy`，Python 标准库 `urllib.request.urlopen()` 不支持 `no_proxy` 中的 CIDR 解析，导致 `http://172.16.51.7:48787/v1/chat/completion/` 请求被错误转发到本地代理并在长文本简析时返回 `HTTP 502: Bad Gateway`。

## 修复内容
- 在 `/Users/kael/Library/Services/hf-model-manager/main.py` 新增 `_should_bypass_proxy(url)` 与 `_open_ai_request(req, timeout, context)`，识别私网/回环/链路本地/CGNAT IP 及 `no_proxy`/`NO_PROXY` 中的 CIDR 网段与主机后缀；
- 命中直连规则时使用 `urllib.request.ProxyHandler({})` 绕过系统/环境变量代理，公网 API 仍保留正常代理行为。

## 验证结论
- `.venv/bin/python -m py_compile main.py` 及 `_should_bypass_proxy` 断言通过（输出 `BYPASS_UNIT_ASSERTIONS_OK`，exit `0`）；
- 在与在线进程完全一致的代理环境变量（`http_proxy=http://127.0.0.1:7898`, `no_proxy=...,172.16.0.0/12,...`）下实测调用 `generate_ai_summary` 分析 `models--google--gemma-4-E4B-it`（26,676 字符 README），成功返回合法 JSON 简析（`GEN_OK keys= ['chinese_title', 'category', 'specs', 'summary', 'strengths', 'hardware_guide']`，exit `0`）。
