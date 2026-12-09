---
id: gearbox_v2_ephemeral_clutch_integration_017
title: 升级机身去壳器接入 Gearbox v2 瞬态局部软前缀变速箱（Turn-Local Pre-Assistant + 64步加性掩码退火）
status: completed
priority: high
tags:
- scheme-a
- v2.2
- gearbox-v2
- soft-prefix
- dual-backend
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

## 任务目标与背景
对接并升级 `Cartridge` 的底座语境去壳离合器：将当前 `#009` `Alidade v1`（全序列 `[0..15]` 句首软前缀，易在长对话中耦合历史 KV 并在抒情题锁定开头定式）正式升级为上游 `invoker #021` 定案验证的 **Gearbox v2 瞬态局部软前缀变速箱**（`vault/sightings/gearbox/qwen3_8b_gearbox_v2_stage1b.safetensors` / `qwen3_8b_gearbox_v2_full.safetensors`）。

## 实施要点
1. **声明式 Gearbox v2 配置与解析（`pipeline/backends/base.py` & `__init__.py`）**：
   - 解析 `format: "gearbox_v2_stage1a"`（及 Stage 2 完整版 `qwen3_8b_gearbox_v2_full.safetensors`），加载四语种轨道 `tracks[lang]`（`zh / en / ja / fr`）各自独立 `L12` 只读拨盘（`apply_b_dec_to_input=false`, `bias=-0.6493`, `temperature=0.5`, `gate_deadzone=0.25`, `latest_turn_window_tokens=96`, `skip_prefix_positions=2`）与挡位软前缀 `{lang}__gear_{gear_name}__p_soft`（`[16, 4096]`，`P_prose / P_laconic / P_socratic / P_scene`）及 `fade_schedule`（`fade_start_step=64`, `fade_biases=[-2.0, -5.0, -10.0, -10000.0]`）。
   - 向后兼容现有 `#009` `Alidade v1` 配置与全部五槽书魂/概念桥卡带（`Style` / `Cognition` / `Concept` / `Logic` / `Bridges` 卡带无需重新训练即可无缝跑在新变速箱上）。
2. **双后端 Turn-Local Pre-Assistant 槽位 + 64 步加性掩码退火（`mlx_backend.py` & `torch_backend.py`）**：
   - 末轮确定性语种路由（`detect_turn_language` -> `zh|en|ja|fr`，未收录或非对话 `require_chat_turn` 直接 $O(1)$ 短路 `g=0`）；
   - `gate_g > 0` 时通过 `find_assistant_header_index` 将 `p_soft` 精准拼接到 `<|im_start|>assistant\n` 正前方 `[split_idx : split_idx+16]`（保留真实句首 Attention Sink `[0, 1]`，历史对话 KV 100% 零污染）；
   - 仅在 `self_attn` 层解码步 `t >= fade_start_step`（64）保持 KV `cache.offset` 单调不变，对 `[split_idx : split_idx+16]` 叠加 4 步渐进负偏置 `(-2.0, -5.0, -10.0, -10000.0)` 实现无 NaN 退场，单轮结束即丢弃瞬态槽位。
3. **播放器与双端验收（`play.py` & `Tests/test_gearbox_v2.py`）**：
   - 新增 `--gearbox` / `--gear {P_prose,P_laconic,P_socratic,P_scene}` 与 `/gearbox` 交互指令；
   - 完成双后端对齐单测及在 `Qwen/Qwen3-8B` 8-bit MLX 上联合五槽《小王子》核心概念卡带的多轮脱壳与技术零误触验证。

## 知识库参考
- `invoker` KB: `gearbox_turn_local_ephemeral_clutch_stage1_findings.md`
- `Cartridge` KB: `rlhf_markdown_shell_and_opening_trajectory.md`
- `Cartridge` KB: `dormant_synaptic_bridge_slot_spec.md`

> Active session: `conversation://1c36fd7a-c4c6-4bdb-8fd0-ae3fe8614cb9`

## 验证结论

### 1. 质量验证（Dual-Backend 单元测试 + 实炉 8-bit MLX 联调）
- **双后端单元测试（含真实 Metal GPU MLX 数值对齐）**：
  - 命令：`uv run --no-sync python -m unittest Tests/test_gearbox_v2.py Tests/test_alidade_clutch_v2_2.py -v`
  - 结果：**18 tests run, 18 passed, 0 skipped, 0 failures/errors**（0.576s）。覆盖：`GearboxFadeSchedule` 有限偏置与步数校验、`gearbox_v2_stage1a` & `gearbox_v2_multigear` 双格式 `.safetensors` + `_config.json` + 嵌入元数据无损往返、`detect_turn_language` (`zh|en|ja|fr|unknown`) 与 `find_assistant_header_index`、1,300+ token 多轮末轮隔离与 $O(1)$ 零前向短路、`TorchBackend` / `MLXBackend` / NumPy `< 1e-5` 数值对齐（Pre-Assistant `[split_idx : split_idx+16]` 拼接、chunked prefill、64 步四段加性掩码退火 `(-2.0, -5.0, -10.0, -10000.0)`、`fp16` 零 NaN、`gate_g=0` 比特级透传、4 槽 + `logic_prompt` + 第 5 槽 `bridges` 共存），以及 `Alidade v1 (#009)` 全部 9 项向后兼容测试、`play.py` CLI/REPL。
- **实炉联合验证（`Qwen/Qwen3-8B` 8-bit MLX + 五槽 `Qwen3-8B_小王子_v2_2_soul` + `qwen3_8b_gearbox_v2_full.safetensors`）**：
  - 兼验 `qwen3_8b_gearbox_v2_stage1b.safetensors`（`gearbox_v2_stage1a`, `zh/en`）与 `qwen3_8b_gearbox_v2_full.safetensors`（`gearbox_v2_multigear`, `zh/en/ja/fr` × 4 档位 `[16, 4096]`）加载通过。
  - **多轮技术转散文脱壳 + 64 步退火**：2 轮 Go `sync.Pool` 压测历史后接中文散文提问，`lang='zh'`, `gear='P_prose'`, `gate_g=0.8713`, `clutch_kv=[353:369]`, `fade_steps_applied=31` (`decode_step=95`, `last_fade_bias=-10000.0`)，零 Markdown 大纲壳。
  - **技术题零误触 & 非对话 $O(1)$ 短路**：Go `sync.Pool` 排障提问 `gate_g=0.0` (`clutch_active=False`) 原生 Markdown 结构完整保留；`raw_prompt=True` 新闻文本 `short_circuited=True` (`missing_assistant_header`)；未收录语种（俄语）`short_circuited=True` (`unsupported_lang:unknown`)。
  - **四挡位切换与多语路由**：`zh` 下 `P_laconic` (7 steps)、`P_socratic` (30 steps)、`P_scene` (81 steps, `fade_steps_applied=17`) 及 `en` `P_prose` (`gate_g=0.9997`, `fade_steps_applied=27`) 均精准命中对应轨道与挡位。
  - **五槽 + Bridges 共存**：小王子驯养/火山提问下 Gearbox (`gate_g=0.7872`, `fade_steps_applied=41`) 与 `pocket_planet_swept_volcanoes` (`max_s=0.9270`)、`taming_mutual_bond` (`max_s=0.5909`) 同步无冲突触发，无大纲壳残留。

### 2. 交付轨迹（Workspace State）
- 已合并写入：`pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`play.py`、`Tests/test_gearbox_v2.py`。
- 已清理全部 `_task_017` 与 `.bak` 临时文件；`dev` 子代理保留挂起待公主验收。

## 演进备注
- 后续已在 `Cartridge #021` 中移除多档位开关（`--gear` / `/gearbox gear` / `set_gearbox_gear` / `gearbox_v2_multigear`），收敛为单语言单一纯结构 `P_prose` 离合器（`gearbox_v2_clutch`）；Turn-Local Pre-Assistant 拼接、64 步退火调度及第 4 槽微胶囊协同通路保持不变。
