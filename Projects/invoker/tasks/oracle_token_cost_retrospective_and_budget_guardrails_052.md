---
id: oracle_token_cost_retrospective_and_budget_guardrails_052
title: Oracle 裁判 Token 消耗复盘与省费护栏设计（12月 gemini-4-hydrogen 账单审计交办）
status: completed
completed_at: 2026-12-23 10:16:19.790000+00:00
priority: high
tags:
- oracle
- cost-optimization
- token-budget
- retrospective
session: conversation://e1393e4f-1b0a-4d7c-9e8d-311d45121152
---

## 审计背景与实证数据（交办来源：conversation://94ed0dc7-d36e-4b62-8c27-c22f42612743）

在 2026-12-03 ~ 12-10 期间，`invoker` 通过 `arcana/oracle.py` 借读 `Cartridge/.env` 与 `pipeline/config.yaml`（`model: gemini-4-hydrogen`，`max_tokens: 16384`）直调 `generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen:generateContent`，三份 SHA-256 磁盘缓存合计落地 **12,115 次** 真实成功 API 请求（不含重试与失败请求）：
- `vault/sightings/oracle_cache/attitude_judge_cache.json`（12-03 ~ 12-07 12:14）：**2,667 次**（620 单评 + 2,047 两两盲评）
- `vault/sightings/value_tree_invariance/oracle_judge_cache.json`（12-07 下午 ~ 12-10 14:37）：**9,184 次**（1,852 单评 + 7,332 两两盲评）
- `vault/sightings/value_tree_invariance_v2/oracle_judge_cache.json`（12-09 21:48）：**264 次**（120 单评 + 144 两两盲评）

12月6日深夜与 `Cartridge` 叠加将旧 Key 预付额度打穿触发 `HTTP 402 RESOURCE_EXHAUSTED`；12月7日更换新 Key（`AQ.Ab8RN...pFJA`）后，7日~10日再次产生近万次高频调用，造成明显账单冲击。

## 已定位的核心浪费放大器
1. **两两双向盲评占比高达 78.6%（9,523 / 12,115）**：`--double-blind-swap` 使每组两两比较发 2 次独立 HTTP 请求，探索期消融实验也大面积全量开双盲对决。
2. **思考型模型未设 `thinkingBudget` 上限**：`arcana/oracle.py` 继承了 `max_tokens: 16384` 且未传 `thinkingConfig` 预算限制；虽然每次裁判最终 JSON 输出仅 ~200 字，但隐藏思考 token 全部按高价 Output Token 计费。
3. **缓存分散与费用黑盒**：缓存分散在 3 处不同目录降低跨实验复用率；同时 `arcana/oracle.py` 未落盘 `usageMetadata`（`promptTokenCount` / `candidatesTokenCount` / `thoughtsTokenCount`），也缺乏运行前调用量预估与预算熔断保护。

## 反思与整改要求
请 `invoker` 基于上述实测数据完成深度复盘，并与用户对齐后落地长期省费护栏：
1. **实验流程复盘**：回顾 12月6日~10日各轮消融中哪些全量两两盲评/重复评测本可避免或降级。
2. **分级裁判策略（Tiered Oracle）**：
   - 探索期/粗筛/参数扫频阶段：使用低成本快模（如 `gemini-3.5-flash-lite` 或低思考档）或本地 MLX 裁判，仅跑单评（Track 1）；
   - 仅当候选进入最终 Top-K 决赛/结项终审时，才升级高阶裁判并按需开启 `--double-blind-swap` 两两盲评。
3. **`arcana/oracle.py` 工程防线**：
   - 显式支持并默认配置合理的 `thinkingConfig` / `thinkingBudget` 上限，收紧裁判专用 `max_output_tokens`（不要无脑继承 Cartridge 全书抽取用的 `16384`）；
   - 统一全局磁盘缓存路径，并记录每次调用的 `usageMetadata`（含 `thoughtsTokenCount`）以便单次运行结束即打印实耗 Token 与估算费用；
   - 增加运行前 `--dry-run` 预估（本次未命中缓存的新增 API 调用数）及默认单次最大 live 请求数/预算熔断阈值（超限必须显式放行）。
4. **知识与规范沉淀**：将复盘结论与「分级裁判 + Token 预算铁律」沉淀至 `invoker/kb/` 与 `IRON_RULES.md`（实际改代码前先与用户确认方案）。

## 实施方案与交付摘要
- **复盘结论**：完成 3 份磁盘缓存（12,115 条，去重后 12,085 条）与 23 份 12 月实验报告全量对账，定位三大浪费源头：`#044~#050` 硬编码全配置 × 3~4 对手双盲（6,000 次逻辑 PW 调用）、`gemini-4-hydrogen` 默认 `thinkingLevel=HIGH` + 继承 Cartridge `max_tokens=16384`（输出含思考 `$7.50/1M`）、缓存分散与 O(N²) 整文件重写。
- **通用分级裁判架构落地**（面向所有未来任务，不动 4 个历史实验脚本）：
  - `arcana/oracle.py` & `arcana/__init__.py`：新增通用底座 `OracleClient`、可扩展 `OracleProfile` 注册表（内置 `offline` / `lan_deepseek` [`http://172.16.51.7:48181/v1`, `deepseek-v4.1-flash`, 免 Key] / `fast` [`gemini-3.5-flash-lite`, `MINIMAL`] / `local_mlx` / `frontier` [`gemini-4-hydrogen`, `LOW`] / `fast_openai`，支持 YAML 扩展与 `/v1/models` 自动探测，内网不可达 fail-fast 不静默升档）；模型感知 `thinkingLevel`/`thinkingBudget` 与解耦 `maxOutputTokens`；DeepSeek `<think>` 剥离与 `reasoning_tokens` 解析；Append-Only JSONL 分命名空间缓存（`vault/sightings/oracle_cache/<namespace>.jsonl`，v2 `decoding_sig` 隔离 + 可选 `reuse_legacy_cache`）；无硬熔断双阶段 Pre/Post-Flight Token 与费用汇报；`AttitudeStanceJudge` 与 `BlindPairwiseJudge` 100% 向后兼容升级。
  - `orrery/attitude_judge.py`：CLI 接入 `--tier` / `--profile` / `--profiles-yaml` / `--thinking-level` / `--thinking-budget` / `--max-output-tokens` / `--reuse-legacy-cache` / `--fallback-tier` / `--dry-run-plan`，报告写入 `oracle_usage_summary`（零密钥）。
  - **知识与规范沉淀**：新增 `kb/oracle_tiered_architecture_and_cost_retrospective.md`，同步更新 `IRON_RULES.md`（`[Global]` / `[Main Agent]` / `[Dev Agent]`）。

## 验证结论
- **质量与功能验证（复用 `dev` 单测证据 + 实机迁移/CLI 验收）**：
  - 单元测试（`dev` 沙箱 4 套全绿，未重复重跑）：`.venv/bin/pytest -q arcana/tests/test_oracle_attitude_judge.py arcana/tests/test_oracle_tiered_client_task_052.py orrery/tests/test_attitude_judge.py orrery/tests/test_architecture_dag.py` -> **`29 passed in 11.28s`**（0 errors, 0 warnings，严格满足 4 层 DAG 无循环依赖）。
  - 旧缓存无损只读导入：`import_legacy_json_caches_to_jsonl` 幂等导入 3 份旧 JSON（12,115 条）-> `vault/sightings/oracle_cache/attitude_stance.jsonl`（**12,085 行 / 10,152,983 字节，去重 30 条，二次运行 0 重复写入，密钥扫描 CLEAN**）。
  - CLI 零警告与 Pre-Flight 实测：`.venv/bin/python -W error::RuntimeWarning -m orrery.attitude_judge --help` 通过；`--tier lan_deepseek --dry-run-plan` 输出 `requests=290 (cached=0, uncached=290) | est_cost=$0.0000 (local/LAN free)`；`--tier frontier --reuse-legacy-cache --dry-run-plan` 命中导入旧缓存 `cached=290, uncached=0 | est_cost=$0.0000`。
- **交付与环境流向**：
  - 本地合入文件：`arcana/oracle.py`、`arcana/__init__.py`、`orrery/attitude_judge.py`、`arcana/tests/test_oracle_tiered_client.py`；原文件已备份至会话 scratch `backups_task_052/`，工作区无 `_task_052` 或 `.bak.py` 残留；待用户验收后标记 `completed` 并决定是否提交 Git。

- **项目级配置补全**：新增根目录 [oracle_profiles.yaml](file:///Users/kael/workbench/magician/oracle_profiles.yaml)，`list_oracle_profiles()` 自动发现并加载该文件（优先级：`built-ins < oracle_profiles.yaml < register_oracle_profile() < INVOKER_ORACLE_PROFILES_YAML < --profiles-yaml`）；重跑 4 套单测 `29 passed in 6.71s`。

- **2026-12-24 实机联调修复（CT 107 / `172.16.51.7`）**：
  - 经 `ssh pve` -> `pct exec 107` 确认 `DepotShip` 内 `workbuddy-proxy`（`https://www.codebuddy.ai`，`credit: 0`）**健康在线**，真实监听端口为 **`48787`**（`48787:8787`），`48181` 无任何服务/配置/历史记录；`/health` 返回 `authenticated=true, token_valid=true`。
  - 已将 `48181 -> 48787` 同步更新至 [oracle.py](file:///Users/kael/workbench/magician/arcana/oracle.py)、[oracle_profiles.yaml](file:///Users/kael/workbench/magician/oracle_profiles.yaml)、[test_oracle_tiered_client.py](file:///Users/kael/workbench/magician/arcana/tests/test_oracle_tiered_client.py) 与 `IRON_RULES.md`。
  - 在 `arcana/oracle.py` 新增 `_open_url()` 对内网/本地 URL 自动走 `urllib.request.ProxyHandler({})` 直连（解决 Python `urllib` 不识别 CIDR `no_proxy=172.16.0.0/12` 导致误走 `127.0.0.1:7898` 代理超时/502 的问题）。
  - 修复 `discover_openai_models()` 兼容 `workbuddy-proxy` 的 `{"models": [...]}`（含 `slug` 回退）返回结构。
  - **实测验收**：`pytest` 4 套单测 `29 passed in 5.36s`；保留 `http_proxy=http://127.0.0.1:7898` 实调 Mac -> `172.16.51.7:48787` 成功发现 **34 个模型**（含 `deepseek-v4.1-flash`），`OracleClient.from_tier("lan_deepseek").judge_json(...)` 返回 `{'ok': True, 'note': '48787直连验证通过'}`、`prompt:69 cand:17 thoughts:12 total:98 cost=$0.0000`。
