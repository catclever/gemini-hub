---
id: gearbox_custom_prefix_first_class_024
title: 支持自定义软前缀一等公民注册、提示词接入与增量热合包 (--stage add-gear)
status: completed
priority: high
tags:
- orrery
- gearbox
- custom-prefix
- alidade
session: conversation://80e15f0d-0a59-4212-b0b2-7aa8bd1e1e0a
---

# 支持自定义软前缀一等公民注册、提示词接入与增量热合包 (--stage add-gear)

## 任务目标与背景
将 Gearbox 自定义软前缀从受限白名单升级为一等公民，使新增软前缀可通过 CLI/JSON 增量热训练并合入现有 GearboxBundle，而不影响或重训现有 16 个前缀与 4 个 L12 拨盘：

1. **移除白名单阻塞并做安全命名校验 (`orrery/gearbox.py`)**：
   - 新增 `validate_gear_name(gear_name: str) -> str`（禁止空串、空白与 `__` 命名空间分隔符，匹配 `[A-Za-z][A-Za-z0-9_-]{0,63}`），在 `GearPrefixEntry.__post_init__`、`run_gearbox_stage2_multigear` 及新增入口统一校验。
   - 移除 `build_arg_parser()` 中 `--gears` 的 `choices=list(STANDARD_GEAR_NAMES)` 硬编码与 `run_gearbox_stage2_multigear` 对 `STANDARD_GEAR_NAMES` 的强限制（仅校验合法档位名及对应语言有指令或 seed 可复用）。保持 `goblins/forage/gearbox_corpus.py` 中 `STANDARD_GEAR_NAMES` 不变以维护核心语料审计。

2. **自定义档位声明与专项训练题接入**：
   - 新增 `CustomGearSpec` 数据类与 `load_custom_gear_specs` / CLI 参数：
     - `--custom-gear LANG GEAR_NAME SYSTEM_PROMPT`（`nargs=3, action="append"`，命令行快速新增）；
     - `--gear-spec PATH`（`action="append"`，支持声明式 JSON，兼容单个对象、`langs` 映射、列表或 `{gear_name: ...}` 形态，支持内联字符串列表、`{"prompt": ...}` 字典列表、或相对/绝对 `.jsonl`/`.jsonl.gz` 路径作为 `prompts` / `eval_prompts`）；
     - `--prompts-jsonl PATH`（可选全局/覆盖训练题文件，默认回退至 `--gearbox-corpora-dir/{lang}/dial_train.jsonl` 的 `prose` 桶）。
     - 若提供了 `eval_prompts` 则优先用于该新增档位评测，否则回退至 `{lang}/dial_eval_heldout.jsonl` 的 `prose` 样本；`score_gear_behavior` 与评测流需自然兼容任意自定义 `gear_name`。

3. **新增极速增量热合包模式 (`--stage add-gear` / `add_custom_gears_to_bundle`)**：
   - 必填 `--seed-bundle`（加载现有 `.safetensors` + `_config.json`，完整保留全部现有语言轨道、`AlidadeRegisterDial` 拨盘、既有档位软前缀及 `fade_schedule` —— **零 SAE 下载、零 L12 重挖、零重训已有前缀**）。
   - 仅针对新声明的 `(lang, gear_name)` 调用 `fit_turn_local_gear_prefix_mlx` 蒸馏（或 `--dry-run-smoke` 离线合成验证），并输出聚焦评测（含与原 `default_gear` 的 `length_ratio_vs_prose` / `shell_clean_rate` / `mean_gate_g` 对比），安全导出更新后的 `GearboxBundle`（支持原地同路径安全写回或新 `--out-dir` / `--bundle-prefix` 输出）。
   - 同步更新 `orrery/__init__.py` PEP 562 延迟导出，并在 `orrery/tests/test_gearbox.py` 补充全离线单元测试与 CLI `--stage add-gear --dry-run-smoke` 零 RuntimeWarning 回归测试。

参考 KB：`~/.gemini/Projects/invoker/kb/gearbox_turn_local_ephemeral_clutch_stage1_findings.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 变更与验收证据（待用户确认后提交并闭环）
- **合并文件**：
  - `orrery/gearbox.py`（4,998 lines）：新增 `validate_gear_name`、`CustomGearSpec`、`load_custom_gear_specs`、`add_custom_gears_to_bundle`、`--stage add-gear`、`--custom-gear`、`--gear-spec`、`--prompts-jsonl`；移除 `--gears` 与 `run_gearbox_stage2_multigear` 中的 `STANDARD_GEAR_NAMES` 硬编码白名单限制；`GearboxBundle.save_pretrained` 改用同目录临时文件 + `os.replace` 原子落盘以安全支持原地增量覆盖。
  - `orrery/__init__.py`（132 lines）：`_LAZY_GEARBOX_ATTRS` 增补 `CustomGearSpec`、`add_custom_gears_to_bundle`、`load_custom_gear_specs`、`validate_gear_name`（维持 PEP 562 延迟导入）。
  - `orrery/tests/test_gearbox.py`（1,606 lines）：由 12 项扩至 17 项单测与 CLI 烟测，覆盖自定义命名校验、三种 JSON `--gear-spec` / `--custom-gear` / `.jsonl` 加载、Stage 2 自定义第 5 档、离线 `add_custom_gears_to_bundle` 零动旧拨盘与旧前缀校验、以及 `--stage add-gear --dry-run-smoke` 零 `RuntimeWarning` 子进程回归。
- **质量与功能验证**：
  - 合入后唯一一次回归执行 `.venv/bin/pytest -q && .venv/bin/python -W error::RuntimeWarning -m orrery.gearbox --stage add-gear --dry-run-smoke` -> `164 passed, 2 skipped in 24.50s`（2 skipped 为既有 GPU-only 对照用例），CLI 退出码 `0`、零 `RuntimeWarning`、`P_dialogue` 双语 `zh/en` 离线热追加 `prose_clean_rate=1.0`、`tech_mean_gate_g=0.0`、`ppl_ratio=1.0`。
- **交付状态**：已合并至工作树（未 `git commit`，待用户确认数据样例与交互设计后随 Stage 2 一并/分段提交并完成闭环）。

- **本地交付凭证**：已通过 `.gitignore` 与敏感信息扫描校验后提交至本地 `main` 分支，Commit SHA：`163833c`（`163833cac6aec6e04c8973869e4bc42b98d4e6d5`，仅含 `orrery/__init__.py`、`orrery/gearbox.py`、`orrery/tests/test_gearbox.py`，未推送远端）。
