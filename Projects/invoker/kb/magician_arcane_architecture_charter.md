---
title: Magician 秘法命名架构宪章（arcana + goblins/forage + astromancy + orrery + vault）
description: 2026-11-30 重构定案（#023）：将 astrolabe 统一更名为 -y 学科尾缀 astromancy/，升格顶层 orrery/，建立
  astromancy.oculus 窄探针目镜门面（FeatureProbe Protocol），确立严格四层单向 DAG（arcana <- goblins.forage
  <- astromancy <- orrery）。
date: '2026-11-30'
domain: architecture-ops
---

# Magician / Invoker 秘法命名架构宪章（`arcana` + `goblins/forage` + `astromancy` + `orrery` + `vault`）

## 1. 顶级学科布局与严格四层单向依赖（DAG）

```text
arcana/（零 SAE 概念的纯白盒推理与评测底座）
  ^
  ├── goblins/forage/（通用文学与多语种 Gearbox 语料）
  │         ^
  └── astromancy/（占星术：母炉锻造 + 钳制 tide + 验卡 rehearsal + 目镜门面 oculus + 体检 sighting + 并行 orbits）
            ^
            └── orrery/（天体仪：突触桥 conjunction + 照准规/变速箱 alidade + 垂直探针 zenith + 预留余温 afterglow）
```

- **`arcana/`（秘法底座 · 零业务耦合）**：
  - `arcana/backends/`（`base.py`, `mlx.py`, `torch.py`）：可插拔白盒引擎抽象（`MLXBackend`、`TorchBackend`、`MockBackend`），支持 `backend="auto"|"mlx"|"torch"|"mock"` 与 `device="auto"|"cuda"|"mps"|"cpu"`；`TorchBackend` 使用原生 `nn.Module.register_forward_hook` 与 `model.generate`。
  - `arcana/conduit.py`：统一 `BackboneAdapter`、开放式模型家族探测（保留 `qwen3` / `qwen3_5` / `gemma4` 显式契约并支持任意标准 Decoder-only 模型）、`torch.Tensor`（含 `torch.bfloat16`）无损透传（`tensor_to_numpy` / `numpy_to_reference_tensor`）、统一层发现（含 `nn.ModuleList`）、全模块 4-bit 禁令（`validate_model_precision`）、`linear_attention` 拒钩、Attention Sink 掩码与 `_check_mlx_gpu` 防双导保护（模块查表已更新为 `astromancy.plate`、`astromancy.sighting.litmus`、`astromancy.oculus`）。
  - `arcana/oracle.py`：双 Provider LLM 盲评与盲评工作表渲染（`BlindPairwiseJudge`、`render_blind_eval_sheet`）。
  - `arcana/metrics.py`：后端无关的生成与健康指标（`generate_with_hooks`、`compute_wmt21_ppl`、`compute_4gram_repetition_rate`、`compute_topic_leakage_rate`、`general_ppl_gate`、`load_wmt21_texts`，保留 `*_mlx_*` 兼容别名）。
  - `arcana/tests/`：独立契约单测集。
  - **禁令**：`arcana/`（含 `arcana/tests/`）禁止导入 `goblins`、`astromancy` 或 `orrery`。
- **`goblins/forage/`（哥布林采矿工坊 · 语料采集与清洗）**：
  - `ledger.py`（条目格式与禁源校验）、`sieve.py`（繁简与标点清洗）、`almanac.py`（110 位作者名录与留出划分）、`vault_intake.py`（Tier-B 私藏入库三检）、`quarry.py`（Tier-A 平行语料）、`gleaner.py`（世俗文学与维基负对照）、`gearbox_corpus.py`（`#021 Stage 0` 多语种变速箱语料）。
  - **禁令**：`goblins/forage/` 禁止导入 `astromancy` 或 `orrery`。
- **`astromancy/`（占星术 · 统一 `-y` 学科尾缀，负责 SAE 母炉锻造、单层钳制、验卡与探针供给）**：
  - 核心铸盘与验卡层：`flux.py`（在线双层激活流）、`plate.py`（SAE 加载与公共批量 JumpReLU 编码原语）、`rings.py`（`PartitionedMatryoshkaSAE`）、`ephemeris.py`（`SparseMetaFurnace`）、`chart.py`（`Cartridge v2` 切片导出与 Hook）、`forge.py`（Colab/本地开窑总控）、`tide.py`（单层软钳制数学，留守 `astromancy` 以彻底消除 `chart -> orrery` 反向依赖）、`rehearsal.py`（Step 3 本地 MLX 验卡展示）。
  - **`astromancy/oculus.py`（目镜 · 窄探针服务门面）**：定义轻量 `@runtime_checkable` `FeatureProbe(Protocol)` 协议，并仅重导出约 14 个供 `orrery/` 消费的公开探针原语（`MLXSAEAdapter`、`PretrainedSAEShard`、`load_and_calibrate_qwen_scope_shard`、`encode_token_jumprelu_batched`、`calibrate_topk_to_jumprelu`、`as_f32_1d`、`as_f32_2d`、`check_mlx_gpu`、`PPMSAEConfig`、`PartitionedMatryoshkaSAE`、`CartridgeSliceHook`、`validate_base_model_precision`、`validate_legal_clamp_mode`、`DEFAULT_NORM_CAP_GAMMA`）。
  - `astromancy/sighting/`（观星校验台）：`litmus.py`、`stratum.py`、`purifier.py`、`touchstone.py`、`charter.py` + `charter.yaml`。
  - `astromancy/orbits/`（正交星轨并行研究线，原 `rel_jepa`）：`chambers.py`、`reagents.py`、`tap.py`、`feedstock.py`、`verify.py`、`recipe.py` + `recipe.yaml`、`runner.py`。
  - **禁令**：`astromancy/` 全目录禁止出现任何 `import orrery` / `from orrery` 反向依赖。
- **`orrery/`（天体仪 · 顶层升格，专注活体神经回路构装与动力学原研）**：
  - `zenith.py`（`#012` 四层垂直母炉探针）、`conjunction.py`（`#014` 跨层稀疏条件突触桥 `M_world: A ⊗ B -> C`）、`alidade.py`（`#018` 星盘照准规 / 后续 `#021` 多档瞬态 KV 变速箱），预留 `afterglow.py` 承接 `#013` 动态门槛与 `#015` 多时间尺度余温、侧向抑制及闭环防自激动力学。
  - `orrery/tests/`：含 `test_architecture_dag.py` 在内，通过 AST 静态强制守卫四层单向 DAG 与 `astromancy.oculus` 窄门面边界。
  - **门面约束**：`orrery/` 中的运行期机制模块消费 SAE 探针原语**必须且只能**通过 `astromancy.oculus` 导入，严禁直接穿透 `astromancy.plate`/`rings`/`chart`/`tide` 或使用历史 `_` 私有导入（仅 Held-out 评估/裁判辅助函数可自 `astromancy.rehearsal` / `astromancy.sighting` 导入）。
- **`alchemy/`、`golemry/`、`goblins/herbalist/`**：2024–2025 历史档案已脱敏清理并配 `README.md` 与 `archive/` 归档。
- **`vault/`（gitignored 本地秘库）**：`corpora/{tier_a,tier_a_lit,gearbox,private_local}/`、`furnaces/`、`cards/`、`bridges/`、`orbits/`、`sightings/{alidade,backbone_comparison,vertical_zenith}/`、`legacy_outputs/`、`private_archive/`。

## 2. 兼容性与防回退规则
- 对外面向 `Cartridge` 与知识库公式的 Python 类名、`.safetensors` 权重格式标识/键名与 `vault/` 资产路径保持原样不变；`pyproject.toml` 保留 `[project] name = "magician-astrolabe"` 与 `uv.lock` 一致。
- 所有层 Hook 内部属性统一采用 `_arcana_*`（`_arcana_orig_call` / `_arcana_hook_refcount` / `_arcana_hook_callbacks` / `_arcana_hook_modifiers` / `_arcana_hook_version`）；PyTorch 端采用原生 `register_forward_hook`。
- CLI 入口模块在 `astromancy/__init__.py`、`astromancy/sighting/__init__.py`、`astromancy/orbits/__init__.py`、`orrery/__init__.py` 均使用 PEP 562 `__getattr__` 延迟导入，确保 `python -W error::RuntimeWarning -m ...` 零警告。
