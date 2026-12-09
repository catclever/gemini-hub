---
title: Orion-26B Cloud Bridge & PVE WebSocket Relay Specification
description: Architecture, WSS wire protocol, zero-disk vision privacy invariants,
  AI Horde fallback, and verified Colab T4 KoboldCpp flags for Orion-26B Cloud Bridge.
date: '2026-11-12'
---

## Architecture Overview

`xiaoan_v2/cloud_bridge/` provides a permanent, ban-safe, multimodal OpenAI-compatible inference gateway connecting `xiaoan_v2` (and local CLI verifiers) to an ephemeral Google Colab T4 GPU running `TheDrummer/Orion-26B-A4B-v1.1` (`KoboldCpp`) while simultaneously farming AI Horde Kudos when idle.

```
[Local Mac / xiaoan_v2 MCP]
       │  HTTPS POST /v1/chat/completions (Bearer BRIDGE_TOKEN, stream=true/false, text + image_url)
       ▼
[User Domain + Lucky Reverse Proxy (DDNS + TLS 1.2/1.3 + HTTP/WSS)]
       │  HTTP / WS -> http://172.16.51.19:18501
       ▼
[PVE Relay Server (relay_server.py on 0.0.0.0:18501)]
       ├──► (Colab Worker Online via WSS /worker/ws) ──► Multiplexed JSON/SSE frames over WSS
       │                                                       │
       │                                                       ▼
       │                                        [Colab Worker Bridge (colab_worker_bridge.py)]
       │                                                       │  http://127.0.0.1:5001/v1/chat/completions
       │                                                       ▼
       │                                        [KoboldCpp Local-Only Server (127.0.0.1:5001)]
       │                                          • Model: Orion-26B-A4B-v1.1-IQ4_XS.gguf (CUDA T4)
       │                                          • Vision: mmproj-f16.gguf (--mmprojcpu, 0 VRAM)
       │                                          • Idle Worker: Embedded AI Horde (--hordekey)
       │
       └──► (No Colab Worker Online & Text-Only Request & HORDE_API_KEY configured)
              ──► Automatic AI Horde Async Fallback (https://aihorde.net/api/v2/generate/text/async)
              (If request contains image_url while worker is offline -> HTTP 503 with clear error, as AI Horde text API does not accept images)
```

## Wire Protocol (`relay_server.py` <-> `colab_worker_bridge.py`)

1. **Worker Registration & Auth**:
   - Endpoint: `WS /worker/ws`
   - Auth: `Authorization: Bearer <BRIDGE_TOKEN>` header (or `?token=<BRIDGE_TOKEN>` query fallback).
   - Handshake message from worker: `{"type": "hello", "worker_id": "...", "model": "TheDrummer/Orion-26B-A4B-v1.1", "vision": true, "capabilities": ["chat", "vision", "stream"]}`.
   - Heartbeat: Application-level `{"type": "ping", "ts": ...}` / `{"type": "pong", "ts": ...}` every 20s to keep Lucky / NAT / Cloudflare / Colab proxies alive indefinitely.
2. **Multiplexed Inference Framing (`request_id`)**:
   - Relay -> Worker (`chat_request`):
     `{"type": "chat_request", "request_id": "<uuid>", "payload": <OpenAI chat/completions JSON body>}`
   - Worker -> Relay (Streaming mode `stream=true`):
     - `{"type": "stream_start", "request_id": "<uuid>", "status_code": 200}`
     - `{"type": "stream_chunk", "request_id": "<uuid>", "data": "<raw SSE data payload string>"}` (relayed immediately as `data: ...\n\n` without buffering)
     - `{"type": "stream_end", "request_id": "<uuid>"}`
   - Worker -> Relay (Non-streaming mode `stream=false`):
     - `{"type": "chat_response", "request_id": "<uuid>", "status_code": 200, "body": <JSON dict>}`
   - Worker -> Relay (Error):
     - `{"type": "chat_error", "request_id": "<uuid>", "status_code": 502, "message": "..."}`
   - Client Disconnect Cancellation:
     - Relay -> Worker: `{"type": "cancel_request", "request_id": "<uuid>"}` so worker aborts upstream `127.0.0.1:5001` HTTP stream cleanly.
3. **Privacy & Security Invariants**:
   - Constant-time token comparison (`hmac.compare_digest`) for `BRIDGE_TOKEN`.
   - Zero disk writes and zero payload logging for `messages` / `image_url` contents (log only metadata: `request_id`, `has_image: bool`, `stream: bool`, latency, token/chunk counts).
   - Configurable max request body size (e.g., 20 MB) to allow high-res base64 images (`data:image/jpeg;base64,...`) without memory abuse.

## Public HTTP Endpoints on `relay_server.py`

- `GET /health`: Public or authenticated lightweight status returning `{"status": "ok", "worker_online": bool, "worker_info": {...}, "horde_fallback_enabled": bool, "uptime_sec": float}` (never leaks secrets).
- `GET /v1/models`: Requires `Bearer <BRIDGE_TOKEN>`; returns OpenAI-compatible model list (`TheDrummer/Orion-26B-A4B-v1.1`).
- `POST /v1/chat/completions`: Requires `Bearer <BRIDGE_TOKEN>`; routes to connected Colab worker via WSS, or falls back to AI Horde async polling when worker is offline and payload has no `image_url`.

## Verified KoboldCpp & Orion-26B Parameters (Colab T4 15GB VRAM)

- **Main GGUF**: `bartowski/TheDrummer_Orion-26B-A4B-v1.1-GGUF` -> `TheDrummer_Orion-26B-A4B-v1.1-IQ4_XS.gguf` (~14.28 GB)
- **Vision Projector**: `mmproj-TheDrummer_Orion-26B-A4B-v1.1-f16.gguf` (run with `--mmprojcpu` to consume 0 GPU VRAM)
- **Verified Launch Flags**:
  ```bash
  ./koboldcpp \
    --model orion.gguf \
    --mmproj orion-mmproj.gguf \
    --mmprojcpu \
    --usecuda --autofit --quantkv q8_0 --usemmap \
    --contextsize 8192 --jinja --queuelimit 10 \
    --host 127.0.0.1 --port 5001 --skiplauncher \
    --hordekey "${HORDE_KEY}" \
    --hordeworkername "${HORDE_WORKER_NAME}" \
    --hordemodelname "TheDrummer/Orion-26B-A4B-v1.1" \
    --hordemaxctx 4096 --hordegenlen 512
  ```
- **Pure-Yuri Prompt Guardrail**: Always include explicit female-only anatomical constraints (`纯百合双女主场景，双方均为柔美少女体态与纤细天鹅颈，严禁出现喉结等任何男性生理特征词汇`) when prompting Orion-26B for Chinese Yuri scenes.
