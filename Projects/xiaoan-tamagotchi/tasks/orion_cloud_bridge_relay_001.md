---
id: orion_cloud_bridge_relay_001
title: 实现并部署 Orion-26B 云桥中转服务与 Colab 出站多模态 Worker (Phase 1)
status: in_review
priority: high
tags:
- cloud-bridge
- orion-26b
- multimodal
- pve
- aihorde
session: conversation://c8d37998-567f-4e8f-b8d0-ce906baff18e
---

# 实现并部署 Orion-26B 云桥中转服务与 Colab 出站多模态 Worker (Phase 1)

## 任务目标与背景
构建并部署 Orion-26B 无审查多模态推理云桥基础设施 (`xiaoan_v2/cloud_bridge/`)，解决 Colab 免费层反向隧道封号风险、图文隐私零落盘流转以及 AI Horde 闲时打工与离线兜底问题：
1. `pyproject.toml`: 基于 `uv` 管理的独立依赖清单（`fastapi`, `uvicorn`, `websockets`, `httpx`, `pytest`）。
2. `relay_server.py`: 常驻于 PVE (`0.0.0.0:18501`) 供 Lucky 域名反代 (HTTPS/WSS) 的中转网关，提供 `/health`、`/v1/models`、`/v1/chat/completions`（兼容 OpenAI Text/Vision + SSE 流式）与 `/worker/ws`（Bearer 鉴权、心跳保活、request_id 多路复用、断连取消、纯内存零落盘转发，以及 Worker 离线时纯文本自动降级 AI Horde 异步轮询）。
3. `colab_worker_bridge.py` & `colab_launch.py`: 运行于 Colab T4 的纯 Python 出站 WSS 桥接客户端与一键启动脚本（本地 `127.0.0.1:5001` 启动 `KoboldCpp` + `Orion-26B-IQ4_XS` + `--mmprojcpu` + `--hordekey`，指数退避重连 Lucky `wss://` 域名，严禁任何反向隧道二进制）。
4. `verify_bridge.py` & `tests/test_cloud_bridge.py`: 端到端命令行验收工具（覆盖 `/health`、流式纯百合文本、Base64 多模态识图、AI Horde 离线兜底）及纯内存 ASGI/WebSocket 单元测试套件。
参考规范：`kb/orion_cloud_bridge_spec.md`、`kb/playbook.md`、`kb/graveyard/colab_koboldcpp_pitfalls.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段进展与沙盒单测证据
- **Dev 子代理 (`1dbfeeb5-292d-4d1b-8622-a1fc0996c76d`) 交付完结**：完成 `xiaoan_v2/cloud_bridge/` 全套 8 个模块编写，并修复了 ASGI 客户端主动断连时半开 WebSocket 协程挂起问题（`WorkerSession.wait_closed()` 竞态退出 + 5s 超时防线）。
- **质量与功能验证（单测单次执行实测指标）**：
  - 命令：`PYTHONDONTWRITEBYTECODE=1 /tmp/xiaoan-cb-venv/bin/pytest -v -c xiaoan_v2/cloud_bridge/pyproject.toml xiaoan_v2/cloud_bridge/tests/test_cloud_bridge.py`
  - 实测结果：`8 passed, 0 failed in 0.29s`（Python 3.15.2, Starlette 1.10.0, Websockets 17.4, HTTPX 0.28.1；全覆盖 `/health`、Bearer 常量时间鉴权、20MB 请求体上限、流式/非流式 WSS 多路复用、断连上游取消、Base64 多模态图片零落盘零日志透传、Worker 离线图片 503 与纯文本 AI Horde 自动降级、重连抢占清理及 Colab 启动参数校验）。

- **中性化命名返工 (`colab-relay`) 与复测完结**：根据用户反馈，彻底移除服务/容器/堆栈/包名/日志器/User-Agent/`owned_by`/默认模型名中的特定角色与模型前缀，统一为通用中性的 `colab-relay` / `colab-worker`（部署于 PVE `CT 107` Dockge `/opt/stacks/colab-relay`），并支持自动从 KoboldCpp `/api/v1/model` 动态同步当前在线模型名及局域网直连 `trust_env=False`。沙盒单测单次验证：`8 passed, 0 failed in 0.33s`。

- **PVE CT 107 (Dockge) 交付与实测流向**：
  - 堆栈路径：`CT 107:/opt/stacks/colab-relay`（镜像 `colab-relay:latest`，容器 `colab-relay`，端口 `0.0.0.0:18501->18501/tcp`）
  - 局域网直连鉴权验收：`/tmp/xiaoan-cb-venv/bin/python xiaoan_v2/cloud_bridge/verify_bridge.py --base-url http://172.16.51.7:18501 --token <BRIDGE_TOKEN> --mode models` -> `[models] status=200 count=1 ids=['colab-worker']`
  - 待用户配好 Lucky 域名反代并启动 Colab Worker 后执行公网全链路 (`--mode all`) 终验闭环。

- **公网 HTTPS + WSS 握手实测全通 (`relay.cathouse.host:7777`)**：
  - 链路：公网/海外代理 -> 主路由 WAN `7777` -> `CT 100` (`172.16.51.254:443`, Lucky TLS) -> `CT 107` (`172.16.51.7:18501`, Dockge `colab-relay`)。
  - `GET https://relay.cathouse.host:7777/v1/models` -> `[models] status=200 count=1 ids=['colab-worker']`。
  - `WSS wss://relay.cathouse.host:7777/worker/ws` -> `WSS_HANDSHAKE_OK: {"status": "ok", "worker_online": true, "vision_ready": true}`（证书校验、TLS 1.3 与 WebSocket Upgrade 全链路实测通过）。
