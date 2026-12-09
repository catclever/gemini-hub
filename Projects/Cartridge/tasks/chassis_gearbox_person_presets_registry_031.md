---
id: chassis_gearbox_person_presets_registry_031
title: 接入开箱 Gearbox 语法人称预设库（chassis/presets/ 与 play.py --gearbox_preset）
status: backlog
priority: medium
tags:
- gearbox
- chassis
- presets
- play-py
- person
session: null
---

# 接入开箱 Gearbox 语法人称预设库（`chassis/presets/` + `play.py --gearbox_preset`）

## 任务目标与背景
上游 `invoker` `#040`（`gearbox_person_clutch_preset_pack_040`）已炼制并验收通过开箱可用的 **「脱壳 + 语法人称」单离合器软 Token 预设包**（`vault/sightings/gearbox/presets/presets_manifest.json`）。
当前 `Cartridge` 在 `#029` 中已使 `pipeline/runtime/gearbox.py` 原生兼容任意 `clutch_objective` 枚举及 `fade_start_step: null` 快路径，且 `play.py` 已支持传入 `--gearbox <path>` 长路径；但尚缺少机身侧 `chassis/presets/` 资产入库、`pipeline/config.yaml` 预设注册表与 `play.py --gearbox_preset`（及 REPL `/gearbox preset`）短名称切换体验。

本卡旨在**严格维持单离合红线**（每次仅静态选挂一个 `P_prose` `.safetensors` 文件，绝不回归已废除的 `gearbox_v2_multigear` 或多软前缀叠拼）的前提下，提供开箱即用的人称视角切换能力。

## 上游待搬运验证资产（均严格 `4.1 MB` 单离合 `gearbox_v2_clutch`）
来源目录：`/Users/kael/workbench/magician/vault/sightings/gearbox/presets/`

| 预设别名 | 建议分级 | 源文件（含对应 `_config.json`） | `clutch_objective` | 适用说明 |
| :--- | :--- | :--- | :--- | :--- |
| `0p_format` | **生产默认** | `qwen3_8b_clutch_0p_format.safetensors` | `pure_format_delta` | 默认机身离合器（四门禁 `1.00`，叠加 `Slot 3 ValueTree ab7` 唯一默认推荐：`0.70` Align / `1.80` Coh） |
| `1p_embodied` | 生产就绪 | `qwen3_8b_clutch_1p_embodied.safetensors` | `pure_embodied_delta` | 第一人称情景扮演（四门禁 `1.00`，16 场景 `93.8%` 锚定 / `0%` 微笑套话 / `0%` 科普误染“我”，不建议与高强度 `ab7` 叠用） |
| `3p_narrator` | 生产就绪 | `qwen3_8b_clutch_3p_narrator.safetensors` | `pure_3p_narrator_delta` | 第三人称小说 / 叙事`“他/她”`（四门禁 `1.00`，10 场景 `100%` 锚定 / `0%` 一二人称侵入 / `74.7%` 零差值） |
| `2p_direct` | 生产就绪 | `qwen3_8b_clutch_2p_direct.safetensors` | `pure_2p_direct_delta` | 平权第二人称`“你”`互动/书信（四门禁 `1.00`，10 场景 `100%` 锚定 / `0%` 说教顾问腔 / `74.1%` 零差值） |

*(注：`qwen3_8b_clutch_1p_dialogue.safetensors` 为仅限日常短对话的实验档，因压抑动作动词会导致 `ValueTree ab7` 截断，是否随包拷入或标为 `experimental` 可在实施时按需决定；详参 `invoker/vault/sightings/gearbox/presets/presets_manifest.json` 校验 SHA-256。)*

## 实施要点
1. **机身预设资产落盘与清单校验（`chassis/presets/` + `pipeline/config.yaml`）**：
   - 将上述生产预设 `.safetensors`、`_config.json` 与裁剪/校验版 `presets_manifest.json` 拷贝入 `Cartridge/chassis/presets/`（保持 `chassis/qwen3_8b_gearbox_v2_delta.safetensors` 默认指向不变）；
   - 在 `pipeline/config.yaml` `chassis:` 节新增 `gearbox_presets_by_model`（如 `qwen3-8b: {0p_format: chassis/presets/qwen3_8b_clutch_0p_format.safetensors, ...}`）。
2. **预设别名解析与安全防冲突校验（`pipeline/runtime/player.py`, `play.py`）**：
   - 新增 `_resolve_chassis_gearbox_preset_path(model_hint, preset_name, config_path)`：按 `preset_name` 解析对应单离合文件路径，文件缺失时报错清晰；
   - 在 `play.py` 新增 `--gearbox_preset`（`choices=["0p_format", "1p_embodied", "3p_narrator", "2p_direct"]`，`default=None`）；
   - 优先级与冲突保护：若用户显式同时传入 `--gearbox <path>` 与 `--gearbox_preset <name>`，显式报错或按清晰优先级处理；若两者共存时卡带启用高强度 `Slot 3 ValueTree ab7` 且选中 `1p_*` 实验档，可打印一行非侵入式警告提示推荐使用默认 `0p_format`。
   - 可选：REPL 支持 `/gearbox_preset <name>` 动态热切换单个预加载权重文件（同样严格只挂载一个 `GearboxRuntimeConfig`，旧权重立即卸载）。
3. **单元测试与真机 smoke 验证（`Tests/`）**：
   - 新增配置解析、预设名解析、`--gearbox` 与 `--gearbox_preset` 互斥/优先级校验、`gearbox_v2_clutch` 单离合不变性及 4 档资产全量可读/SHA-256 校验单测。

## 关联参考
- 上游来源：`invoker #040`（`gearbox_person_clutch_preset_pack_040`）、`invoker` KB `kb/gearbox_person_clutch_preset_pack_findings.md`
- 关联 `Cartridge` 任务：`#029`（已合入纯格式 delta 与 `TurnProbeIsolationSpec`）、`#028`（Slot 3 `ValueTree` 共存，可独立推进互不阻塞）

> 交接备注：本卡由 `invoker` `#040` 完结后为 `Cartridge` 侧创建，保持 `backlog` 与空 `session`，待后续 `Cartridge` 会话认领实施。
