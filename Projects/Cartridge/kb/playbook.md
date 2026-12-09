---
title: Cartridge 研发与测试运维手册 (Playbook)
description: Cartridge v2.4 标准环境管理、135 项全量单测、forge.py 制卡总管线、胶囊两阶段炼囊及评测运行命令手册（移除已废弃
  v2.0 命令）。
date: '2026-12-06'
---

# Cartridge v2.4 研发与测试运维手册 (Playbook)

> **说明**：本手册覆盖现行 `LSA-Cartridge v2.4` 环境同步、全量单测、制卡总管线（`pipeline/forge.py`）、胶囊两阶段解耦炼制、量化评测与卡带验证命令。对话器机身升级另行维护，本手册不展开机身参数。

---

## 环境同步与全量单元测试

- **同步本地环境（Apple MLX / PyTorch 共存）**：
  ```bash
  uv sync
  ```
- **运行全部单元测试（共 135 项，涵盖双后端等价性、母炉红线、制卡总管线与胶囊 Linter）**：
  ```bash
  uv run --no-sync python -m unittest discover -s Tests -v
  ```
- **凭证环境变量设置（禁止写入 `pipeline/config.yaml`）**：
  ```bash
  export CARTRIDGE_LLM_API_KEY="your_api_key_here"
  ```

---

## 一、统一四真槽制卡流水线（`pipeline/forge.py`）

默认配置文件：`pipeline/config.yaml`（中文 `Style` 默认 `PP-MSAE L18+L24`，`Cognition` 默认 `Qwen-Scope W64K L15+L18`，`Qwen/Qwen3-8B` 严禁 `4bit`）。

### 1. 仅执行 LLM 文本挖掘与缓存（无需 GPU / 模型权重，`--extract_only`）
```bash
uv run python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --slots style,cognition,concepts \
  --output_dir cartridges/Qwen3-8B_小王子_v2_4 \
  --extract_only
```

### 2. 一键全流程制卡 + 出厂门禁验证（Style + Cognition + Concepts `world_base`）
```bash
uv run python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --slots style,cognition,concepts \
  --backend auto \
  --precision auto \
  --model Qwen/Qwen3-8B \
  --ppl_texts_file pipeline/input/modern_transfer_30.txt \
  --output_dir cartridges/Qwen3-8B_小王子_v2_4
```
*(若同时炼制指定角色的限知主观覆写，可附加 `--concept_personas "小王子,飞行员"` 或 `--known_ip`；若需更严格门禁可附加 `--strict_capsule_lint`。)*

### 3. 纯炼第 4 槽概念胶囊底包（跳过大模型加载与门禁）
```bash
uv run python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --slots concepts \
  --skip_gate \
  --output_dir cartridges/小王子_concepts_only
```

### 4. 仅重炼某槽并继承已有卡带（`--base_card` 热混搭）
```bash
uv run python pipeline/forge.py \
  --book 小王子/小王子.txt \
  --slots style \
  --base_card cartridges/Qwen3-8B_小王子_v2_4 \
  --output_dir cartridges/Qwen3-8B_小王子_style_refresh
```

---

## 二、第 4 槽 `Concepts v2` 独立解耦炼囊（`pipeline/miners/capsules/overlay_miner.py`）

### 1. Step 1：单独生成全书 `world_base` 客观底包
```bash
uv run python -m pipeline.miners.capsules.overlay_miner \
  --book 小王子/小王子.txt \
  --output_dir pipeline/output/LittlePrince_world_base \
  --strict
```

### 2. Step 2：直接消费 `world_base` 提取独立角色主观覆写包（无需重读原著）
```bash
uv run python -m pipeline.miners.capsules.overlay_miner \
  --world_base_pack pipeline/output/LittlePrince_world_base \
  --persona_overlay "小王子" \
  --output_dir pipeline/output/LittlePrince_overlay_prince \
  --merged_output_dir pipeline/output/LittlePrince_merged_prince \
  --strict
```

*(注：第 3 槽 `Attitude` 当前为代码预留槽 `pipeline/miners/attitude/base.py`，待 `#023` 定型后补入标准命令。)*

---

## 三、量化评测与双后端运行验证

1. **三维量化基准评测（话题泄漏率 + 4-gram 复读率 + 消偏盲评 / PPL 门禁）**：
   ```bash
   uv run python pipeline/evaluate.py \
     --backend auto \
     --model_path Qwen/Qwen3-8B \
     --cartridges cartridges/Qwen3-8B_小王子_v2_4 \
     --input_file pipeline/input/modern_transfer_30.txt \
     --ppl_texts_file pipeline/input/test_sentences.txt
   ```
2. **交互式加载卡带对话与对比评测（MLX `8bit` / Torch `bf16`）**：
   ```bash
   uv run python play.py --backend auto --model_path Qwen/Qwen3-8B-8bit --cartridge cartridges/Qwen3-8B_小王子_v2_4
   uv run python compare.py --backend auto --model_path Qwen/Qwen3-8B-8bit --cartridge cartridges/Qwen3-8B_小王子_v2_4
   ```
