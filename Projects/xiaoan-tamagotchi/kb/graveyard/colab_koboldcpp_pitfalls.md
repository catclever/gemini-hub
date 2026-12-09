---
title: Colab + KoboldCpp + Reverse Proxy Anti-Patterns & Pitfalls
description: Post-mortem of KoboldCpp removed flags, Colab reverse-tunnel ban risk,
  reverse-proxy non-streaming timeouts, Python 3.15 TLS EOF errors, AI Horde vision
  limitation, and Yuri prompt gender locking.
date: '2026-11-12'
---

## Anti-Patterns & Historical Pitfalls

1. **Obsolete KoboldCpp CLI Flags (`--share`, `--multiuser`, `--hordeconfig`)**:
   - *Symptom*: `koboldcpp: error: unrecognized arguments: --share`.
   - *Root Cause*: Modern `koboldcpp-linux-x64` removed `--share`, `--multiuser`, and `--hordeconfig`. Queue concurrency is controlled via `--queuelimit <N>` and AI Horde uses explicit `--hordekey`, `--hordeworkername`, `--hordemodelname`, `--hordemaxctx`, `--hordegenlen`.
2. **Running Reverse-Tunnel Binaries (`--remotetunnel` / `cloudflared` / `ngrok`) on Google Colab**:
   - *Risk*: Colab free-tier anti-abuse scanners actively flag reverse-proxy tunnel binaries (`cloudflared`, `ngrok`, `bore`), risking session termination or GPU restriction.
   - *Fix*: Bind `koboldcpp` strictly to `127.0.0.1:5001` (no `--remotetunnel`) and connect outbound from Colab using pure-Python WebSockets (`colab_worker_bridge.py`) to the user's own Lucky WSS domain on PVE.
3. **Non-Streaming Long Generation Timeouts Over Reverse Proxies**:
   - *Symptom*: Non-streaming `POST /v1/chat/completions` (`stream: false`) for 800+ token generations stalls for >90s and gets dropped by reverse proxies (`TimeoutError` / `524`).
   - *Fix*: Default to SSE streaming (`"stream": true`) end-to-end across Client -> Relay -> WSS -> Colab Worker -> KoboldCpp, plus 20s WSS `ping`/`pong` heartbeats.
4. **Python 3.15 OpenSSL 3 TLS 1.3 `SSLEOFError` with `urllib.request`**:
   - *Symptom*: `ssl.SSLEOFError: [SSL: UNEXPECTED_EOF_WHILE_READING]` when using raw `urllib` against edge TLS proxies.
   - *Fix*: Use `httpx` / `websockets` with proper `User-Agent` headers, explicit timeouts, and `SSLContext` (`OP_IGNORE_UNEXPECTED_EOF` where supported on OpenSSL 3).
5. **AI Horde Multimodal Blind Spot**:
   - *Limitation*: AI Horde's `POST /api/v2/generate/text/async` endpoint only accepts text prompts and cannot process `image_url` attachments.
   - *Fix*: Route multimodal vision requests (`image_url`) exclusively through the private WSS worker channel to KoboldCpp (`--mmproj` + `--mmprojcpu`); return explicit `503` if worker is offline when an image is attached, reserving AI Horde fallback strictly for text-only requests.
6. **Pure-Yuri Male Anatomical Hallucination Without Explicit Gender Lock**:
   - *Symptom*: Without physiological negative constraints, `Orion-26B` occasionally emitted `"喉结滚了一下"` during intense scenes due to general romance corpus priors.
   - *Fix*: Inject explicit female-only physiological guardrails in system prompt (`双方均为纯女性柔美少女体态，纤细天鹅颈，严禁出现喉结等任何男性生理特征词汇`).
