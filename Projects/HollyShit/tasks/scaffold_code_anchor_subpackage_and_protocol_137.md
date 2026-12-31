---
id: scaffold_code_anchor_subpackage_and_protocol_137
title: 搭建顶层 code_anchor 代码锚点皮层子包骨架、通用帧协议与 Step-0 证伪蓝图
status: completed
priority: high
tags:
- architecture
- code_anchor
- universal_brain
session: conversation://e2cdb31a-1179-401f-b07e-f937abdcb630
---

# 搭建顶层 code_anchor 代码锚点皮层子包骨架、通用帧协议与 Step-0 证伪蓝图

## 变更概述
- 新建仓内顶层平行子包 `code_anchor/`（含 `__init__.py`、`protocol.py`、`README.md` 及 `l0_ast/`、`cartridges/`、`trace_sandbox/`、`probes/` 四个子模块骨架）。
- 在 `code_anchor/protocol.py` 中明确定义与自然语言 `#129/#133` 严格同构的模态无关契约 `UniversalAnchorSpec (K_e=4 × 256-D = 1024)`、`ActiveSymbolPoolSpec`、`CartridgeLayer (L0~L3)` 与 `ExecutionStateDeltaSpec`，确立 `model/` 保持 100% 通用双脑内核、严禁反向依赖 `code_anchor/` 的单向依赖铁律。
- 在集中式元数据目录 `design/brainstorms/2026-12-31_code_anchor_universal_brain_and_step0_probe.md` 落盘完整四层架构与 Step-0 0-CU 三门证伪探针规格（后续实现单独立项为 `#138`）。

## 验证结论
- **质量与功能验证**：执行 `PYTHONPATH=. .venv/bin/python -c "import ast, pathlib, code_anchor..."` 校验子包全层级导入、协议维度不变量（`flat_dim == 1024`, `len(slot_order) == 4`, `max_beat_tokens <= 20`）以及全仓 AST 反向依赖扫描；实测 `Exit Code 0`，输出 `PASS: code_anchor skeleton verified, flat_dim=1024, 0 reverse imports across model/ and training/`。
- **交付与环境流向**：本地工作区 `/Users/kael/workbench/HollyShit/code_anchor/` 骨架已就位（未提交 Git，待 Step-0 探针 `#138` 细节确认后推进实现）。
