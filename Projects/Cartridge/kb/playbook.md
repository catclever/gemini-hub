---
title: Cartridge 研发与测试运维手册 (Playbook)
description: Cartridge v2.6 标准环境管理、226 项全量单测、BookSoulLedger + Mode A/B + ConceptAtlas
  v2 forge.py 四槽制卡总管线、胶囊两阶段炼囊及 play/compare/evaluate 运行手册。
date: '2026-12-22'
---

# Cartridge v2.6 研发与测试运维手册 (Playbook)

> **说明**：本手册覆盖现行 `LSA-Cartridge v2.6` 环境同步、226 项全量单测、四真槽全编译制卡总管线（`pipeline/forge.py`：Style + 零合成 Slot 2 + 零-SAE Slot 3 Value Forest/Token-0 + Slot 4 `concept_atlas_v2_4`）、胶囊两阶段解耦炼制、量化评测与双后端运行命令。

---

## 环境同步与全量单元测试

- **同步本地环境（Apple MLX / PyTorch 共存）**：
  ```bash
  uv sync
  ```
- **运行全部单元测试（20 套正规单测文件、共 226 项；请在具备 Apple Metal GPU 访问权限的宿主机环境运行）**：
  ```bash
  uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v
  ```
- **凭证环境变量设置（禁止写入 `pipeline/config.yaml`）**：
  ```bash
  export CARTRIDGE_LLM_API_KEY="your_api_key_here"
  ```

---

## 一、统一四真槽制卡流水线（`pipeline/forge.py`）

默认配置文件：`pipeline/config.yaml`（中文 `Style` 默认 `PP-MSAE L18+L24`；`Slot 2 Cognition` 默认零合成多话题引擎 `mode_a: L15/20/22` 或 `mode_b: L15/18`；`Slot 3 Attitude` 默认 `ValueForest` `probe=[20], steer=[20,22,24]` + `lead_anti=true`；`Slot 4 Concepts v2` 默认自动编译 `concept_atlas_v2_4` [`dual_mood_centered` + `semantic_gated_1hop`, `max_active=3`, `max_tokens=240`, `fade_start_step=null`]；默认机身离合器锁定 `0p_format`；`Qwen/Qwen3-8B` 严禁 `4bit`）。

### 1. 仅执行 LLM 文本挖掘与缓存（无需 GPU / 模型权重，`--extract_only`）
```bash
uv run python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --slots style,cognition,concepts \
  --output_dir cartridges/Qwen3-8B_小王子_extract \
  --extract_only
```

### 2. 基于 `BookSoulLedger` + 胶囊包一键锻造完整四槽 Mode A 精装共栖卡带（含出厂门禁）
```bash
uv run --no-sync python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --book_ledger pipeline/output/LittlePrince_book_soul_ledger_v2 \
  --capsule_pack pipeline/output/LittlePrince_v24_merged_all_v2 \
  --slots style,cognition,attitude,concepts \
  --cohab_mode mode_a \
  --backend auto \
  --precision auto \
  --model Qwen/Qwen3-8B \
  --ppl_texts_file pipeline/input/modern_transfer_30.txt \
  --output_dir cartridges/Qwen3-8B_小王子_v2_6_full_mode_a
```
*(若沿用既有卡带的 Style 切片而仅重编 Slot 2 + Slot 3 + Slot 4，可加 `--base_card <old_card>` 并将 `--slots` 设为 `cognition,attitude,concepts`；生成热插拔零耦合 Mode B 卡带时改 `--cohab_mode mode_b`；跳过图谱编译可加 `--skip_concept_compile`。)*

### 3. 纯炼第 4 槽概念胶囊底包（跳过大模型加载与门禁）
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

1. **量化基准与 Pre-Assistant 门禁评测（`pipeline/evaluate.py`，支持 v2.6 共栖与分槽消融）**：
   ```bash
   uv run --no-sync python pipeline/evaluate.py \
     --backend auto \
     --model_path Qwen/Qwen3-8B \
     --cartridges cartridges/Qwen3-8B_小王子_v2_6_full_mode_a \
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
     --cartridge cartridges/Qwen3-8B_小王子_v2_6_full_mode_a \
     --concept_persona 小王子
   ```
   - 常用运行参数：
     - 机身人称预设：`--gearbox_preset {0p_format,1p_embodied,2p_direct,3p_narrator}`
     - 概念图谱热挂与限知：`--concept_atlas <p1,p2>`、`--concept_stage <n>`、`--concept_persona <name>`、`--concept_router`、`--concept_1hop`、`--no_concepts`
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
     --cartridge cartridges/Qwen3-8B_小王子_v2_6_full_mode_a \
     --cartridge_b cartridges/Qwen3-8B_小王子_v2_6_mode_b
   ```
