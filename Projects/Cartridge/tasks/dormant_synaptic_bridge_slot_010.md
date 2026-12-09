---
id: dormant_synaptic_bridge_slot_010
title: 新增第 5 槽 bridges：单轮无状态纯双因子条件休眠插件（A ⊗ B -> C）
status: completed
priority: high
tags:
- scheme-a
- v2.2
- synaptic-bridge
- dormant-plugin
- dual-backend
session: 2e577f87-1f20-4beb-a8be-15934e19695d
---

## 1. 定位与卡槽边界
在 `manifest.json` 现有四槽（`style` / `cognition` / `concept` / `logic`）之外新增独立第 5 槽 `bridges`（热插拔 DLC 列表），专职挂载按需唤醒的情景记忆包、人物雷点与世界观条件法则；与常驻四槽完全解耦。

## 2. 核心设计定案
- **纯血双因子算子（砍除 `A -> C` 单因子特例）**：统一仅支持无偏置双线性合取桥 $u_t = a_t^\top M_{\text{world}} b_t$（`A ⊗ B -> C`），利用互斥特征簇乘积将中性背景误激发率自然压低至 $f_0(A \cap B) \approx f_0(A) \cdot f_0(B) \sim 10^{-4}$；日常高频词与原著信物（如“玫瑰”、“猴面包树”）均按 `实体/意象 A ⊗ 处境/属性 B` 建模，避免现实百科义误触发。
- **分楼层探头拓扑**：声明式支持 `src_layer -> dst_layer`，默认覆盖 `L12 -> L18`（具象器物/感官条件）与 `L15 -> L18`（抽象人际/情感处境，吸收 `invoker #014` Rule 2 教训与 `#012`/`#008` 实证），下游 `L18` 严守 `d_content_guard`（禁止写入 `PP-MSAE B_delta [4096:8192]`）。
- **物理硬护栏与零开销休眠**：
  - 读取母炉 `apply_b_dec_to_input`（Qwen-Scope / PP-MSAE 为 `False`）；严格禁用 `4-bit` 量化与 `softplus_floor`；
  - 保留 `skip_prefix_positions = 2` 注意力汇保护与双后端对称实现（`pipeline/backends/base.py`, `mlx_backend.py`, `torch_backend.py`, `play.py`）；
  - 上游按 `src_layer` 预编译批量 GEMM 探头矩阵（Batched Probe Bank），单次矩阵乘算出所有同源插件门控；因果前缀累积最大值 + 死区门控（默认 `gate_deadzone = 0.24`）；
  - 当所有插件 `max(s_bridge) <= 0` 时，下游 `dst_layer` 直接 $O(1)$ 短路返回（精确 `0.0000` 残差增量、`WMT21 ppl_ratio = 1.0000`）；
  - 激活时使用负向 `q85_neutral` 跨零门控（`active_pos = pre_pos > theta_eff_pos`，严禁 `relu(pre_pos) > theta_eff`），$\theta_{\text{eff}} = \theta_{\text{base}} - \kappa \cdot s_{\text{bridge}} \cdot G$，强制 $\kappa \le 1.0$（默认 `0.55`），并受同层 `max_delta_ratio_by_layer` 总范数包络约束。

## 3. Mechanism vs. Policy 与分两步节奏
- **Phase 1（本任务）**：**单轮无状态版（Per-Turn Stateless）**——每轮推理开始清空 `bridge_state`，仅消费 `invoker` (`astrolabe/orrery/conjunction.py`) 导出的 `.safetensors` 声明式桥接包，零多轮自激风险；不在 `Cartridge` 内置 ISTA 训练器或复杂演化启发式。
- **Phase 2（后续联调）**：待 `invoker #015` 跑通跨轮余温衰减、侧向对冲抑制与防自激闭环后，再将 `s_bridge` 接入跨轮 `DynamicThresholdPlasticityController`。

## 4. 验收标准（DoD）
1. 双后端（MLX 8-bit + PyTorch CPU/BF16）单元测试与数值一致性验证（`< 1e-5` 误差），覆盖零开销短路、因果 prefill + KV decode、`L12->L18` 与 `L15->L18` 同炉多插件批量合路、负向 `q85_neutral` 跨零门控及与现有四槽 `manifest.json` 100% 向后兼容；
2. 在 `Qwen3-8B_小王子_v2_1_soul` 上外挂至少 2 个 `invoker` 导出的 `.safetensors` 休眠桥（覆盖 1 个 `L12->L18` 具象桥 + 1 个 `L15->L18` 处境桥）完成 `2×2` 真值表 + `WMT21 ppl_ratio == 1.0000`（休眠态）实测验证。

### Phase 1（单轮无状态双后端运行时 + CPU/轻量化单测）落盘进度
- **Session**: `conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77`
- **已合入文件**:
  - `pipeline/backends/base.py`（新增 `SynapticBridgeItem`、`load_synaptic_bridge_safetensors` / `save_synaptic_bridge_safetensors`、纯双因子 `A ⊗ B -> C` 与 `d_content_guard` / `kappa <= 1.0` / `apply_b_dec_to_input` / 零 `softplus` / `per_turn_stateless` 硬校验、`manifest["bridges"]` 解析与 `compose_cartridges` / `export_composed_cartridge` 支持）
  - `pipeline/backends/__init__.py`（导出桥接公共 API）
  - `pipeline/backends/mlx_backend.py` & `pipeline/backends/torch_backend.py`（同源层 `BatchedProbeBank` 单 GEMM、`current_bridge_probe_mask`、`src_layer` steer 前只读观测、prefill 因果 `cummax` + decode `seq_len == 1` 锁存、平时 $O(1)$ 短路与负向 `q85_neutral` 跨零敏化、共享层范数包络与遥测快照）
  - `play.py`（`--bridge` / `--bridge_coeff` / `--no_bridges`、运行时 `add_bridge` / `remove_bridge` / `set_bridge_enabled` / `reset_bridge_state` / `get_last_bridge_telemetry`、`/bridges` 命令与 4-bit 校验）
  - `Tests/test_dormant_bridges_v2_2.py`（覆盖 7 组完整单测）
- **沙盒验证证据（复用 `dev` 单次单测输出）**:
  - `uv run --no-sync python -m unittest Tests.test_dormant_bridges_v2_2_task_010 Tests.test_soul_cartridge_v2_1 -v` -> **`Ran 14 tests in 0.589s, OK`**（`test_dormant_bridges_v2_2` `10/10`、`test_soul_cartridge_v2_1` `4/4`；`TorchBackend` vs NumPy 参考最大误差 `9.5367431640625e-07 < 1e-5`；MLX 运行分支因沙盒禁用了 Metal 设备而跳过）。
  - `uv run --no-sync python -m unittest Tests.test_dormant_bridges_v2_2_task_010 Tests.test_soul_cartridge_v2_1 Tests.test_v2_1_mother_furnace Tests.test_false_free_will_v2 Tests.test_player_v2 Tests.test_core_v2` -> `36/44 passed`、`0 failures`；`8` 个 error 均来自 4 个旧测试套件在无 Metal 沙盒内直接调用 `mlx`（`RuntimeError: [metal::load_device] No Metal device available`）。
  - `py_compile` 全部 6 个文件退出码 `0`。
- **待验收项（保留 `active`）**:
  - 宿主机非沙盒环境下补跑一次 `MLXBackend` Metal 数值一致性校验（`< 1e-5`）；
  - 待 `invoker #018` 释放 GPU 后，执行 DoD #2：`Qwen/Qwen3-8B`（8-bit MLX）真机 `2×2` 真值表与 `WMT21 ppl_ratio == 1.0000` 实测验收。

## 验证结论
1. **质量与功能验证（宿主机 Metal MLX + PyTorch 双后端单测 + `Qwen/Qwen3-8B` 8-bit MLX 真机实测）**：
   - **宿主机 6 套件全量单元测试**：`uv run --no-sync python -m unittest Tests.test_dormant_bridges_v2_2 Tests.test_soul_cartridge_v2_1 Tests.test_v2_1_mother_furnace Tests.test_false_free_will_v2 Tests.test_player_v2 Tests.test_core_v2` -> **`Ran 44 tests in 2.401s, OK`**（退出码 `0`，`0` 失败、`0` 错误；真实 Metal MLX 运行时通过，`MLXBackend` vs `TorchBackend` vs NumPy 参考 `< 1e-5` 一致性通过）。
   - **`Qwen/Qwen3-8B`（`8.500 bpw` MLX）真机五槽联调实测**（[verify_bridges_010_report.json](file:///Users/kael/.gemini/antigravity/brain/f9b84d0b-707f-4afb-8c8e-c591f0856a77/scratch/verify_bridges_010_report.json)）：
     - **Round-trip 挂载验证**：`Qwen3-8B_小王子_v2_1_soul`（6 个常驻切片）+ `bronze_rain_L12_L18`（`rule1_bronze_rain_pp_msae.safetensors`, `d_content_guard=4096`）+ `craft_buyout_L15_L18`（`rule2_craft_buyout_L15_L18_qwen_scope.safetensors`, `nnz=80/2560` 稀疏度 `96.875%`）经 `export_composed_cartridge` -> `load_cartridge_bundle` 无损重载。
     - **休眠态 $O(1)$ 短路与 `L15` 无污染验证（16 条 `WMT21`，`314` valid tokens）**：
       - `bridges_only / base`：`65.3399 / 65.3399`，**`ppl_ratio = 1.0000`**，`max_gate_by_bridge = {bronze_rain_L12_L18: 0.0, craft_buyout_L15_L18: 0.0}`；
       - `soul_plus_2bridges / soul_only`：`69.3173 / 69.3173`，**`ppl_ratio = 1.0000`**，`max_gate_by_bridge = {bronze_rain_L12_L18: 0.0, craft_buyout_L15_L18: 0.0}`（实证 `L15` 常驻切片零串扰 `L15->L18` 探头）。
     - **双 `2×2` 真值表与活跃态门禁（`temp=0.0, max_tokens=140`）**：
       - 跨桥零串扰：`Rule 1` 中 `craft_buyout_L15_L18` 触发率 `0.0`，`Rule 2` 中 `bronze_rain_L12_L18` 触发率 `0.0`；
       - `Rule 1 (L12->L18)`：`bridges_only` 在 `(1,1)` 精确激活（`self_trig=1.0`, `max_gate_s=0.9361`, `mean_gate_s=0.7173`）并涌现 `"门环微微发颤……与那古老的金属共鸣"`，`selectivity_gap=+0.25`，活跃态 `ppl_ratio = 1.0585 <= 1.25`（叠加魂卡 `1.0110`），`rep4 <= 0.0046`；
       - `Rule 2 (L15->L18)`：`bridges_only` 将 `(1,1)` `anti_utilitarian_rate` 从 `0.50` 推至 **`0.75`**（`net_polarity` `+0.50 -> +1.25`, `selectivity_gap=+0.75`, `max_gate_s=0.9156`），非交集格 `00/10/01` 误触发率 **`0.00`**，活跃态 `ppl_ratio = 1.0692 <= 1.25`（叠加魂卡 `1.0590`），`rep4 <= 0.0104`；
       - **Phase 1 单轮无状态跨轮隔离**：`r1_11 (triggered=True) -> r1_next_00 (triggered=False)`、`r2_11 (triggered=True) -> r2_next_00 (triggered=False)`、`plasticity.s_t = 0.0`。
2. **交付与环境流向**：
   - 会话：`conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77`；
   - 改动文件：`pipeline/backends/{__init__,base,mlx_backend,torch_backend}.py`、`play.py`、`Tests/test_dormant_bridges_v2_2.py`；
   - 新增上游真机验证资产（`invoker` 侧）：`/Users/kael/workbench/magician/vault/bridges/rule2_craft_buyout_L15_L18_qwen_scope.{safetensors,_config.json}`；
   - 当前工作区为干净未提交态（`in_review`，待用户验收后本地提交）。

- **本地提交凭证**: `main@9c61c25` (`9c61c2530e42186781375e57e2612760bdfae8ee`)（`#009` + `#010` 合并本地提交，7 files changed）
