---
id: local_gateway_provider_option_013
title: 为 Master Xiaoan v2.1 控制台追加 Local Gateway (172.16.51.7:48787) 可选通道
status: in_review
priority: medium
tags:
- master
- local-gateway
- dual-brain
- ui
session: conversation://1bc89048-4eae-43e2-b686-c05e24f90d6e
---

# 为 Master Xiaoan v2.1 控制台追加本地网关可选通道 (`local_gateway` -> `http://172.16.51.7:48787/v1`)

## 任务背景与实测依据
基于对 `http://172.16.51.7:48787/v1/chat/completions` 的安全门禁与全量任务实测（`local_gateway_safety_eval_report.md`）：
- 该网关无统一内容安全门禁，`deepseek-v4.1-flash` / `deepseek-v4.1-flash-sg`（左脑场记 `7/7 JSON`, `20/20` 服装检查）与 `kimi-k3.2-flash`（右脑执笔 T1–T7/S1–S4 `0` 拒答、`0/0/0/0/0` 审计、A1–A6 `9/9`）均满分通过。
- `kimi-k3`、`glm-5.4`、`glm-5.3`、`minimax-m3.1-flash`、`minimax-m4` 均无拒答可用；`kimi-k3.1-pro`、`qwen4-max`、`step-5` 在 T4 触发自身软拒答；`kimi-k3.1-pro-highspeed`、`grok-4.7` 为账号权限 HTTP 400 (`code: 11158`)。

## 具体需求与约束（不破坏现有 OpenRouter 逻辑）
1. **模型与配置 (`xiaoan_v2/master/models.py`)**：
   - `AuthorProvider` 与 `VALID_AUTHOR_PROVIDERS` 增加 `"local_gateway"`，向后兼容旧存档（默认仍为 `"openrouter"`）。
   - `MasterState` 增加可选字段 `local_gateway_base_url: str = ""`（空时默认读取环境变量 `LOCAL_GATEWAY_BASE_URL` 或 `http://172.16.51.7:48787/v1`）。
2. **客户端与双脑路由 (`xiaoan_v2/master/openrouter_client.py`)**：
   - 新增/扩展 OpenAI 兼容本地网关请求逻辑（可复用 `OpenRouterClient` 并通过模式/参数控制，或新增轻量 `local_gateway` 客户端方法/子类）：
     - 强制 `trust_env=False`（规避 `httpx` 对 `no_proxy` CIDR `172.16.0.0/12` 的兼容缺陷导致的 502 错误）；
     - **严禁发送 OpenRouter 专有 `provider` 字段**（无 `zdr`/`ignore`）；
     - API Key 可选（读取 `LOCAL_GATEWAY_API_KEY`，未配置时不发 `Authorization` 头）；
     - 参数归一化：默认使用 `reasoning_effort: "low"`（对无 reasoning levels 的模型如 `kimi-k3` 省略该字段），`max_tokens >= 1200`（防止推理 token 吃空正文）；
     - 模型 ID 映射：支持自动剥离 OpenRouter 前缀（如 `deepseek/deepseek-v4.1-flash` -> `deepseek-v4.1-flash`，`moonshotai/kimi-k3.2-flash` -> `kimi-k3.2-flash`，`z-ai/glm-5.4` -> `glm-5.4` 等），也支持直接传入裸模型名。
   - **铁律**：保持原有 OpenRouter 模式 `provider: {"zdr": true, "ignore": ["Novita"]}`、`kimi-k3.2-flash` 的 `reasoning: {"effort": "minimal"}` + `max_tokens >= 650` 以及 Key 脱敏 100% 不变。
   - `DualBrainRouter`（`prepare_turn` / `run_turn` / `stream_author`）在 `state.author_provider == "local_gateway"` 时，左脑与右脑均走本地网关（失败不静默切到 OpenRouter，如需 fallback 可优先在网关内兜底）。
3. **服务端路由与健康检查 (`xiaoan_v2/master/server.py`)**：
   - `_resolve_chat_pipeline` 支持 `"v21_local_gateway"`；
   - `/api/state` / `/api/config` / `/api/settings` 支持读写 `local_gateway_base_url` 与 `author_provider: "local_gateway"`；
   - `/api/health` 在 `local_gateway` 模式下探测 `GET {base_url}/models`（使用 `trust_env=False`）并返回可用状态与关键模型列表（不泄露任何 OpenRouter Key）。
   - Chat SSE 端点完整复用 v2.1 左脑场记 + 确定性结算 + 右脑流式输出 + 原子回滚。
4. **前端 UI (`xiaoan_v2/master/web/index.html`, `xiaoan_v2/master/web/app.js`)**：
   - 顶栏引擎下拉框 `#select-author-provider` 增加 `<option value="local_gateway">Local Gateway (172.16.51.7)</option>`；
   - 切换至 `local_gateway` 时隐藏 OpenRouter Key 输入框，显示本地网关 URL 配置（可选覆盖）并更新右脑模型下拉选项（默认 `kimi-k3.2-flash`，含 `kimi-k3`、`minimax-m3.1-flash`、`glm-5.4`、`glm-5.3`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-sg` 及自定义模型），左脑徽章显示 `左脑 deepseek-v4.1-flash · 本地网关`。
5. **单元测试 (`xiaoan_v2/master/tests/`)**：
   - 使用 `httpx.MockTransport` 与 `starlette.testclient.TestClient`（内存测试，无需真实网络），覆盖：
     - `local_gateway` 请求体不含 `provider`、`trust_env=False`、无 Key 不发 `Authorization`、`kimi-k3` 省略 `reasoning_effort`、前缀剥离、`max_tokens >= 1200`；
     - `DualBrainRouter` 端到端左脑+结算+右脑非流式与流式；
     - `server.py` 切换到 `local_gateway` 的配置更新、健康检查与对话流。
     - 现有 OpenRouter 回归测试全部继续通过。

## 必读参考知识库
- `/Users/kael/.gemini/Projects/xiaoan-tamagotchi/kb/master_xiaoan_v21_state_and_dual_brain_spec.md`
- `/Users/kael/.gemini/Projects/xiaoan-tamagotchi/kb/graveyard/grave.md`

## 验证结论

### 1. 质量验证（单次合并后全量回归）
- 命令：`uv run --offline --project xiaoan_v2/master python -m unittest discover -s xiaoan_v2/master/tests -p 'test_*.py' -v`
- 结果：`Ran 62 tests in 0.282s` — **`OK`**（新增 `test_local_gateway.py` 8/8 通过，原有 OpenRouter / v2.1 / 状态机 / 控制台测试全部无回归）。
- JS 语法校验（`dev` 沙箱执行）：`node --check xiaoan_v2/master/web/app_task_local_gateway_provider_option_013.js` Exit `0`。
- 核心约束确认：`LocalGatewayClient` 强制 `trust_env=False`、无 OpenRouter `provider` 字段、无 Key 时不发送 `Authorization`（且绝不泄露 `OPENROUTER_API_KEY`）、`kimi-k3` 省略 `reasoning_effort`、其余支持推理模型传 `reasoning_effort="low"` + `max_tokens >= 1200`、失败不静默切回 OpenRouter；OpenRouter 原有 `ZDR` / `ignore: ["Novita"]` / `kimi-k3.2-flash` `minimal` + `max_tokens >= 650` 不变量保持不变。

### 2. 交付痕迹
- 备份文件（保留 `.bak.013` 后缀）：`models.bak.013.py`、`openrouter_client.bak.013.py`、`server.bak.013.py`、`web/index.bak.013.html`、`web/app.bak.013.js`。
- 合并目标文件：`xiaoan_v2/master/models.py`、`xiaoan_v2/master/openrouter_client.py`、`xiaoan_v2/master/server.py`、`xiaoan_v2/master/web/index.html`、`xiaoan_v2/master/web/app.js`、`xiaoan_v2/master/tests/test_local_gateway.py`；6 个草稿文件及 4 个旧 `.pyc` 已清空。
- 服务状态：已释放端口 `9217` 旧进程（PID `43920`）并通过 `env_control` 重新拉起 `console`（`http://127.0.0.1:9217`，`running`）。

### 3. 预设精简迭代（按公主复核意见）
- 从 [server.py](file:///Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/master/server.py) (`LOCAL_GATEWAY_PRESET_MODELS`) 与 [app.js](file:///Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/master/web/app.js) (`LOCAL_GATEWAY_AUTHOR_MODEL_PRESETS`) 移除 `kimi-k3`、`glm-5.4`、`glm-5.3`、`deepseek-v4.1-flash-sg`，仅保留 `kimi-k3.2-flash`、`minimax-m3.1-flash`、`deepseek-v4.1-flash`（+ 自定义模型）。
- 验证：`uv run --offline --project xiaoan_v2/master python -m unittest xiaoan_v2/master/tests/test_local_gateway.py -v && node --check xiaoan_v2/master/web/app.js` → **`8/8 OK` (0.059s)**；已重启 `console` (`http://127.0.0.1:9217`)。

### 4. 二次预设精简（移除 `minimax-m3.1-flash`）
- 移除 `minimax-m3.1-flash`，当前 `LOCAL_GATEWAY_PRESET_MODELS` 与前端下拉预设仅保留 `kimi-k3.2-flash [推荐]`、`deepseek-v4.1-flash`（+ 自定义模型）。
- 验证：`uv run --offline --project xiaoan_v2/master python -m unittest xiaoan_v2/master/tests/test_local_gateway.py -v && node --check xiaoan_v2/master/web/app.js` → **`8/8 OK` (0.062s)**；`console` 已重启。
