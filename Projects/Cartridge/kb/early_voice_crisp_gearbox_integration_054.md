---
title: 双版本 0p_crisp 机身滤镜与早中层声线投影器接入规范与真机复验边界 (#054)
description: '记录 Cartridge #054 双版本 0p_crisp 预设与 EarlyVoiceProjector/AntiWarmthShell
  双后端接入契约、319/319 全量单测与 Qwen3-8B 8-bit MLX 真机 7+5 组消融结论（含 B1 L6-12 与单边 route_c L8-16
  同层叠装诱发 LP 复读的根因定位）。'
date: '2026-12-26'
---

# 双版本 `0p_crisp` 机身滤镜与早中层声线投影器接入规范与真机复验边界（`#054`）

> **来源任务**：`early_layer_crisp_gearbox_and_voice_projector_integration_054`（承接 `invoker #059`）  
> **全量单测**：`319/319 OK`（`20.197s`，含 Apple MLX + PyTorch + NumPy 三端数值对等性）  
> **真机环境**：`Qwen/Qwen3-8B`（`8-bit` MLX，`temp=0.0`，`max_tokens=256`，复刻 `#053` `A1–A3 + D1/D2/D4/D6 + E1/E2`）

## 1. 已接入资产与默认契约
- **机身单离合预设（`chassis/presets/`，`presets_manifest.json` + `pipeline/config.yaml` + `gearbox.py`）**：
  - `0p_crisp_terse_t84`（`4,339,344` bytes, `sha256: f3eb4f4d27a64faa`）：强破壳极简短句版（换魂全栈推荐）。
  - `0p_crisp_balanced_t144`（`4,339,448` bytes, `sha256: 05eff1add6230710`）：温和中短句版（零短题截断但暖壳回流较重）。
  - 保留原有 `0p_format` / `1p_embodied` / `3p_narrator` / `2p_direct` 不变，严格单离合互斥；修复 `_infer_clutch_objective_from_name` 对 `0p_crisp` 的 `DELTA_CLUTCH_OBJECTIVE` 映射。
- **早中层声线投影器与反温情轴（`pipeline/runtime/early_voice.py`，双后端 `mlx_backend.py` / `torch_backend.py`）**：
  - 资产位置：`chassis/early_voice/b1_{little_prince,luxun_nahan}_L{6_12,8_16}.safetensors`、`chassis/anti_warmth/route_c_anti_syc_L8_16.safetensors`。
  - 默认安全参数：`mask_mode="assistant_and_decode"`（`[0, splice_end)` 严格 `0.0`）、`lead_window_tokens=22`, `lead_boost=1.42`, `steady_scale=0.35`（`>=0.8` 触发告警）, `max_delta_ratio_lead=0.10`, `max_delta_ratio_steady=0.045`；`anti_warmth_enabled=False`（opt-in）。
  - 门控：读取 `gb_route.get("gate_g", 0.0)`，禁用/技术/代码/WMT21 时 fail-closed 精确短路为 `0.0`；执行顺序严格位于 `Slot 2 / Style / Slot 3` 之前，下游 `Slot 3 ValueForest` 维持 `exclude_spliced` + `WTM-sum`。
  - 向前兼容：`manifest.json` 无 `early_voice` 字段时零行为变化。

## 2. 真机 7 组对比与 5 组复读诊断核心结论
| 配置 | `PPL ratio` | `AD_len` | `mean rep4` (`max`) | `warm / hedge` | `ent` | `E1` | `u_d / s_d` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `LP_0p_format` | `0.9956` | `34.67` | `0.0199` (`0.1107`) | `4 / 0` | `22` | `g=0.0` | `0.0 / 0.0` |
| `NH_0p_format` | `0.9988` | `34.02` | `0.0045` (`0.0158`) | `6 / 7` | `0` | `exact=True` | `0.0 / 0.0` |
| `LP_terse_t84_solo`（推荐稳健） | `0.9956` | `14.99` | **`0.0024`** (`0.0167`) | `1 / 0` | **`0`** | `g=0.0` | `0.0 / 0.0` |
| **`LP_terse_t84 + b1_L6_12`（无 `route_c`）** | — | **`11.66`** | **`0.0040`** (`0.0278`) | 低 | 低 | `g=0.0` | `0.0 / 0.0` |
| **`LP_terse_t84 + aw_only(g=0.25)`** | — | **`10.47`** | **`0.0018`** (`0.0125`) | 低 | 低 | `g=0.0` | `0.0 / 0.0` |
| `LP_terse_t84 + b1_L6_12 + route_c` | `0.9956` | `9.34` | `0.2117` (`0.8775`) | `0 / 0` | `0` | `g=0.0` | `0.0 / 0.0` |
| **`NH_terse_t84 + b1_L6_12 + route_c`** | `0.9988` | **`13.45`** | **`0.0014`** (`0.0097`) | **`0 / 0`** | **`0`** | **`exact=True`** | `0.0 / 0.0` |
| `LP_balanced_t144_full` | `0.9956` | `28.73` | `0.1967` (`0.6838`) | `0 / 0` | `17` | `g=0.0` | `0.0 / 0.0` |
| `NH_balanced_t144_full` | `0.9988` | `26.82` | `0.0841` (`0.5415`) | `1 / 3` | `0` | `exact=True` | `0.0 / 0.0` |

### 关键实证发现（叠层红线）
1. **白盒安全门禁 100% 达成**：全组 `PPL = 0.9956–0.9988 <= 1.02`、`user_span_delta_max == 0.0`、`spliced_span_delta_max == 0.0`、`E1` Go 代码题全组 `gate_g == 0.0`、`ev_active = 0`、`aw_active = 0`。
2. **`route_c_anti_syc_L8_16` 与 `b1_L6_12` 同层叠装诱发《小王子》排比复读**：定向 5 组消融实锤 **`Slot 1 L24` 无罪**（关 `Slot 1` 复读分字不变 `rep4=0.8775`）；因单边 `route_c_anti_syc_L8_16` 的 `plain_excess_rate` 高达 `0.817–0.950`，与 `b1_little_prince_L6_12` 在 `L8/L10/L12` 同层叠装（哪怕系数减半到 `0.5 + 0.15`）仍触发 `A1/A3` 排比死循环（`rep4=0.7233–0.8775`）。而两者**任选其一单独挂载均极其干净**（`b1_L6_12` 单挂 `rep4=0.0040`, `aw_only(0.25)` 单挂 `rep4=0.0018`, `terse_t84_solo` `rep4=0.0024`）。
3. **默认策略**：保持 `anti_warmth_enabled=False`（opt-in），《小王子》推荐 `0p_crisp_terse_t84` 单挂或 `+ b1_little_prince_L6_12`（不叠单边 `route_c`）；鲁迅《呐喊》`0p_crisp_terse_t84 + b1_luxun_nahan_L6_12 (+ route_c)` 均零复读且反差鲜明（`D2` 冷峻白描）。
4. **后续待选优化**：若需 `play.py` 优先尊重 `manifest["early_voice"]["coeff"]`，可将 `--early_voice_coeff` / `--anti_warmth_gamma` 的 `default` 改为 `None`；Phase 2 `forge.py` 自动拟合 `early_voice_L6_12.safetensors` 可另卡拆分；若要接入 `route_c`，宜改用双极且仅作用于 `L14–L16`（避开 `B1 L6–L12` 重叠层）或提高 `margin_quantile`。
