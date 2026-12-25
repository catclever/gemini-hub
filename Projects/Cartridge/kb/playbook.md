---
title: Cartridge 研发与测试运维手册 (Playbook)
description: Cartridge v2.7 标准环境管理、302 项全量单测、单 L24 Style + 零摘要 BookActivator Slot
  2 + ValueForest 自动寻层/c2a_tapa_bal + 1D 动态正交 + ConceptAtlas v2 hard_gate 的 forge.py
  四槽制卡与 play/compare/evaluate 运维手册。
date: '2026-12-25'
---

# Cartridge v2.7 研发与测试运维手册 (Playbook)

> **说明**：本手册覆盖现行 `LSA-Cartridge v2.7` 环境同步、302 项全量单测、四真槽全编译制卡总管线（`pipeline/forge.py`：单 `L24` 低冲突反鸡汤 `Style` `#037` + 零摘要整书 `BookActivator` `#046` 或零合成多话题 `Slot 2` + 零-SAE `Value Forest` / 跨模型自动寻层 / `c2a_tapa_bal` / `WTM-sum` `#044` + 1D `active_delta` 动态正交 `#045` + `Slot 4 concept_atlas_v2_4` `hard_gate` & `strict_no_write` `#047`；原 `#046` 实验性 `ISM` 已于 `#048` 彻底剥离）、胶囊两阶段解耦炼制、量化评测与双后端运行命令。

---

## 环境同步与全量单元测试

- **同步本地环境（Apple MLX / PyTorch 共存）**：
  ```bash
  uv sync
  ```
- **运行全部单元测试（302 项全量回归；请在具备 Apple Metal GPU 访问权限的宿主机环境运行）**：
  ```bash
  uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v
  ```
- **凭证环境变量设置（禁止写入 `pipeline/config.yaml`）**：
  ```bash
  export CARTRIDGE_LLM_API_KEY="your_api_key_here"
  ```

---

## 一、统一四真槽制卡流水线（`pipeline/forge.py`）

默认配置文件：`pipeline/config.yaml`（`Style` 单 `L24` `group_a_active_only, alpha=0.65, max_delta_ratio=0.09, k=12`；`Slot 2 Cognition` 支持 `--slot2_source book_activator` 零摘要整书 `L18/20/22` 或默认 `book_ledger` 多话题引擎；`Slot 3 Attitude` `ValueForest` `WTM-sum` + `c2a_tapa_bal` + `lead_anti=true` + `--slot3_auto_layers`；`Slot 4 Concepts v2` `concept_atlas_v2_4` + `hard_gate` + `strict_no_write`；机身默认 `0p_format` 纯格式差值离合器；`Qwen/Qwen3-8B` 严禁 `4bit` 与 `linear_attention`）。

### 1. 仅执行 LLM 文本挖掘与缓存（无需 GPU / 模型权重，`--extract_only`）
```bash
uv run python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --slots style,cognition,concepts \
  --output_dir cartridges/Qwen3-8B_小王子_extract \
  --extract_only
```

### 2. 一键锻造 `v2.7` 四槽 Mode A 精装共栖卡带（零摘要 `BookActivator` Slot 2 + 出厂门禁）
```bash
uv run --no-sync python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --book_ledger pipeline/output/LittlePrince_book_soul_ledger_v2 \
  --capsule_pack pipeline/output/LittlePrince_v24_merged_all_v2 \
  --slots style,cognition,attitude,concepts \
  --slot2_source book_activator \
  --cohab_mode mode_a \
  --backend auto \
  --precision auto \
  --model Qwen/Qwen3-8B \
  --ppl_texts_file pipeline/input/modern_transfer_30.txt \
  --output_dir cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a
```

### 3. 零 LLM 增量热换 Slot 2 为 `v2.7 BookActivator`（无损复用既有卡带 Slot 1/3/4）
```bash
uv run --no-sync python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --base_card cartridges/Qwen3-8B_小王子_v2_6_full_mode_a \
  --slots cognition \
  --slot2_source book_activator \
  --cohab_mode mode_a \
  --backend auto \
  --precision auto \
  --model Qwen/Qwen3-8B \
  --output_dir cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a
```
*(若沿用 `BookSoulLedger` 零合成多话题通路，改用 `--slot2_source book_ledger`；生成热插拔零耦合 Mode B 卡带时改 `--cohab_mode mode_b`；跨模型自动寻层可加 `--slot3_auto_layers`；跳过图谱编译可加 `--skip_concept_compile`。)*

### 4. 纯炼第 4 槽概念胶囊底包（跳过大模型加载与门禁）
```bash
uv run python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --slots concepts \
  --skip_concept_compile \
  --skip_gate \
  --output_dir cartridges/小王子_concepts_only
```

---

## 二、第 4 槽 `Concepts v2` 独立解耦炼囊（`pipeline/miners/capsules/overlay_miner.py`）

### 1. Step 1：单独生成全书 `world_base` 客观底包
```bash
uv run python -m pipeline.miners.capsules.overlay_miner \
  --book 小王子/小王子.txt \
  --output_dir pipeline/output/LittlePrince_v24_world_base \
  --strict
```

### 2. Step 2：直接消费 `world_base` 提取独立角色主观覆写包（无需重读原著）
```bash
uv run python -m pipeline.miners.capsules.overlay_miner \
  --world_base_pack pipeline/output/LittlePrince_v24_world_base \
  --persona_overlay "小王子" \
  --output_dir pipeline/output/LittlePrince_v24_overlay_prince_v2 \
  --merged_output_dir pipeline/output/LittlePrince_v24_merged_prince_v2 \
  --strict
```

---

## 三、量化评测与双后端交互运行验证

1. **量化基准与 Pre-Assistant 门禁评测（`pipeline/evaluate.py`，支持 v2.7 共栖与分槽消融）**：
   ```bash
   uv run --no-sync python pipeline/evaluate.py \
     --backend auto \
     --model_path Qwen/Qwen3-8B \
     --cartridges cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a \
     --cohab_mode mode_a \
     --input_file pipeline/input/modern_transfer_30.txt \
     --ppl_texts_file pipeline/input/test_sentences.txt
   ```
   *(支持分槽排查参数：`--no_slot2`、`--no_slot3`、`--slot2_coeff <float>`、`--slot3_coeff <float>`、`--style_coeff <float>`。)*

2. **交互式对话与四槽热控（`play.py`）**：
   ```bash
   uv run --no-sync python play.py \
     --backend auto \
     --model_path Qwen/Qwen3-8B \
     --cartridge cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a
   ```
   - 常用运行参数：
     - 机身人称预设：`--gearbox_preset {0p_format,1p_embodied,2p_direct,3p_narrator}`（默认 `0p_format`）
     - 概念图谱热挂与限知：`--concept_atlas <p1,p2>`、`--concept_stage <n>`、`--concept_persona <name>`（默认 `None` 客观旁白）、`--concept_router`、`--concept_1hop`、`--no_concepts`
     - 跨槽混搭：`--cognition_card <dir> --attitude_card <dir> --cohab_mode mode_b`
   - REPL 运行时指令：
     - `/concepts [on|off|stage <n|all>|persona <id|none>|router <mode>|1hop <mode>|mount <p>|unmount|stats|explain]`
     - `/slot2 [on|off|coeff <val>|swap <dir>|stats]`
     - `/slot3 [on|off|coeff <val>|swap <dir>|stats]`
     - `/cohab [mode_a|mode_b|stats]`、`/gearbox_preset ...`、`/style ...`、`/amnesia`、`/clear`

3. **双卡并排对比评测（`compare.py`，Base vs Cartridge A vs optional Cartridge B）**：
   ```bash
   uv run --no-sync python compare.py \
     --backend auto \
     --model_path Qwen/Qwen3-8B \
     --cartridge cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a \
     --cartridge_b cartridges/Qwen3-8B_小王子_v2_6_mode_b
   ```
