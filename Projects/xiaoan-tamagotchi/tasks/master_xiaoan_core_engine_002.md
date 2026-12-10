---
id: master_xiaoan_core_engine_002
title: Phase 1A：主小安核心状态引擎与流式 Orion-26B 客户端
status: in_review
priority: high
tags:
- xiaoan-v3
- phase-1
- master-engine
session: conversation://48f699ca-11b2-4407-8d17-fcec5c63192f
---

# Phase 1A：主小安核心状态引擎与流式 Orion-26B 客户端

## 任务目标与背景
Xiaoan V3 Phase 1A（Master-First 极简可控起步）：构建独立干净的 `xiaoan_v2/master/` 核心引擎与流式 Orion-26B 客户端。

核心模块与需求：
1. `xiaoan_v2/master/models.py`：纯数据 Schema（`MasterState`、`KaelinaStatus`、`CognitionItem`、`PunishmentLedgerItem`、`OpenAvatarSnapshot`、`PromptProfile`）。仅主小安持有 `kaelina_status`（兴奋度、主导欲、疲劳度、情绪推测、反推就绪度）与长期认知/历史账本；
2. `xiaoan_v2/master/store.py`：原子 JSON 持久化（`xiaoan_v2/data/master_state.json` 与 `xiaoan_v2/data/master_prompts.json`），支持热编辑、预设保存与一键重置；
3. `xiaoan_v2/master/prompt_compiler.py`：将人设模板 + 强制百合性别锁（`双方均为纯女性柔美少女体态，纤细天鹅颈，严禁出现喉结等任何男性生理特征词汇`）+ `core_cognition` + `punishment_ledger` + `kaelina_status` + 仅限 `lifecycle == "open"` 的分身感官投影，编译为 OpenAI `messages` 并输出可观测编译结果；
4. `xiaoan_v2/master/orion_client.py`：基于 `httpx.AsyncClient` 的强制 SSE 流式客户端（严禁使用 `urllib`，规避 Python 3.15 TLS EOF 与反代非流式超时），支持切换公网 `https://relay.cathouse.host:7777`、LAN `http://172.16.51.7:18501` 与离线 `mock` 调试模式；
5. `xiaoan_v2/master/tests/test_master_core.py`：全内存 pytest 单元与异步流式测试。

参考 KB：`kb/orion_cloud_bridge_spec.md`、`kb/playbook.md`、`kb/graveyard/colab_koboldcpp_pitfalls.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 `dev` 沙盒单测实测证据）：使用 `mcp_server/.venv/bin/python`（CPython 3.12.12, `httpx 0.28.1`）执行 `PYTHONPATH="$(dirname "$STAGE")" "$PY" -m unittest discover -s "$STAGE/tests" -p "test_*.py" -v` 与 `tomllib` 校验，结果 **`17 passed, 0 failed, 0 skipped`（0.032s）**，`pyproject.toml` 合法，覆盖模型序列化、原子存储、仅 OPEN 分身过滤、百合性别锁、SSE 流式与 Mock 回退。
- **交付与环境流向**：7 个正式文件已由 `merger` 逐字节校验落盘至 `xiaoan_v2/master/`（零 `_task_002` 残留），待 Phase 1B 控制台联调后交由用户整体验收。
