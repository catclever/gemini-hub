---
id: refactor_magician_arcana_astrolabe_architecture_016
title: 重构 magician 现代栈为 arcana + goblins.forage + astrolabe + vault 奇幻命名架构
status: completed
priority: high
tags:
- refactor
- architecture
- astrolabe
- arcana
session: conversation://bf21ef40-17c6-4dad-a689-79fef4f76a14
---

# 重构 magician 现代栈为 arcana + goblins.forage + astrolabe + vault 奇幻命名架构

## 任务目标与背景
将 magician 工作区现代代码与数据按 Option B（全面复古奇幻命名体系）+ Way 1（根目录独立 arcana 底座）重构：建立 arcana/、goblins/forage/、astrolabe/ 与 gitignored vault/；原样保留 2024-2025 历史脚本（alchemy/*.py、goblins/*.py、golemry/*）；清理跨模块私有依赖与阶段号命名，同步落位 #014 synaptic_bridge -> astrolabe/orrery/conjunction.py，保证 118 项 pytest 与零 RuntimeWarning CLI 冒烟全绿。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与架构验证 (Quality & Architecture Verification)
- **全量单元测试**：`cd /Users/kael/workbench/magician && .venv/bin/pytest -q`（Exit Code: `0`）——共收集 `118` 项测试，`117 passed, 1 skipped in 13.83s`（`test_mlx_vs_numpy_parity_when_gpu_available` 在无 Metal GPU 沙箱内按设计跳过）。
- **零 RuntimeWarning CLI 冒烟校验**：
  - `.venv/bin/python -W error::RuntimeWarning -m astrolabe.forge --dry-run-smoke`（Exit Code: `0`，输出 `萧红`/`沈复`/`刘鹗` 三作者干燥测试摘要）
  - `.venv/bin/python -W error::RuntimeWarning -m astrolabe.orrery.conjunction --help`（Exit Code: `0`）
  - `.venv/bin/python -W error::RuntimeWarning -m astrolabe.orrery.zenith --help`（Exit Code: `0`）
  - `.venv/bin/python -W error::RuntimeWarning -m astrolabe.orrery.rehearsal --help`（Exit Code: `0`）
  - `.venv/bin/python -W error::RuntimeWarning -m astrolabe.orbits.runner --help`（Exit Code: `0`）
- **单向依赖 DAG 与私有引用检查**：
  - `grep -rn "from alchemy\.\|import alchemy\." arcana goblins/forage astrolabe` → `0` matches
  - `grep -rn "from astrolabe\.\|import astrolabe\.\|from goblins\.\|import goblins\." arcana` → `0` matches
  - `grep -rn "from astrolabe\.\|import astrolabe\." goblins/forage` → `0` matches
  - `grep -rn "^from .* import.*_" astrolabe/orrery/conjunction.py` → `0` matches
- **Vault 资产搬迁完整性**：`alchemy/data/` 已迁入 `vault/{corpora,furnaces,cards,bridges,orbits,sightings}` 并清除原目录，2024–2025 历史脚本（`alchemy/*.py`、`goblins/*.py`、`golemry/*`）未做任何修改或误提交。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **Git 提交**：`main` 分支提交 `33a1767`（`refactor(magician): establish arcana/astrolabe/goblins.forage architecture and land #014 conjunction bridge`，55 files changed，已剔除 `alchemy/.venv` 并重建根目录 `.venv` 与 `uv.lock`）。
- **元数据同步**：已同步更新 `~/.gemini/Projects/invoker/IRON_RULES.md`、`kb/playbook.md`，并新增 `kb/magician_arcane_architecture_charter.md`。
