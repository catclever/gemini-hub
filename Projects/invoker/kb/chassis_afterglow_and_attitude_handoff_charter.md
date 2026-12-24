---
title: 下游 Cartridge 分工对齐：机身通用 Afterglow 引擎与第 3 槽条件价值态度（Attitude）原研契约
description: '确立 invoker 与下游 Cartridge「双引擎机身 × 四真槽卡带」原研契约：invoker #015 产出通用机身 Afterglow
  多通道余温引擎，新增 Attitude 原研任务攻克取代静态 Logic 的条件价值态度因果突触与多立场竞争仲裁。'
date: '2026-12-01'
domain: architecture-ops
---

# 下游 Cartridge 分工对齐：机身通用 `Afterglow` 引擎与第 3 槽「条件价值态度（`Attitude`）」原研契约

**定案日期**：2026-12-01  
**协作项目**：`invoker` (`magician@orrery`) $\to$ `Cartridge`

---

## 1. 两项移交/对齐原研定位（对应 Cartridge「双引擎机身 × 四真槽」）

下游 `Cartridge` `#007 / #008 / #012 / #017` 真机实测确认最终分工：**概念记忆与多切面世界观（`Concepts`）留归 Cartridge 做词表/SAE嗅探+单轮瞬态微胶囊；而“通用跨轮心理余温”与“纯潜空间条件价值态度”两块需要深层动力学突破的课题，统一收归 `invoker` 原研定型后声明式导出 `.safetensors`：**

1. **机身通用余温引擎 `Afterglow`（归口 `invoker #015` · `orrery/afterglow.py`）**：
   - 历史错占 `Cartridge` 第 3 槽的 `theta_t = theta_base - s_t * G_j` 动态门槛敏化（`#007`），实质是所有角色通用的对话心理震动马达，应升级为**通用机身第二引擎**（与 `#021 Gearbox v2` 并列）。
   - 需在 `invoker #015` 打通：正交多情绪通道（如悲伤 / 戒备 / 暖意 / 烦躁）、快慢双时间尺度衰减巩固、对立态侧向对冲抑制、多轮自激闭环防锁死相图，以及接收下游槽 3/4 `afterglow_impulse` 的标准化接口。
2. **卡带第 3 槽「条件价值态度（`Attitude`）」（新立 `invoker` 原研卡 · `orrery/attitude.py`）**：
   - `Cartridge #008/#012` 揭示两项痛点：① 静态 `Logic` 切片与常驻 `Cognition`（`#64155/#2754`）严重重合，沦为无条件文青滤镜；② `Cartridge #012` 反证跨层 SAE 突触恰恰最擅长**「处境触发 -> 180° 态度极性反转」**（如猴面包树从呵护翻成连根拔除）。
   - 因此由 `invoker` 原研打造**正交于常驻 `Cognition`（平时思维透镜）**的「条件价值态度突触回路」：平时 `s = 0` 严格休眠（`WMT21 ppl_ratio = 1.0000`），仅当探测到特定伦理困境或人际处境时爆发角色独有的爱憎立场（可与 `Afterglow` 联动产生情绪余波）。

---

## 2. 共同遵守的下游物理底座红线
- 底座：`Qwen/Qwen3-8B`（8-bit MLX / bf16 Torch，严禁 4-bit）；SAE 编码严格执行 `apply_b_dec_to_input = False`（`Qwen-Scope W64K` 与 `PP-MSAE`）、禁止全局 `softplus_floor`、禁止非风格写入 `PP-MSAE B_delta [4096:8192]`。
- 面向上游导出必须保持纯声明式 `.safetensors` + `_config.json`，并充分考虑 `L18` 上 `Style(thought)`、`Cognition`、`Attitude` 同层共存时避免相互覆盖或被 `L24 Style` 冲刷（参考 `#012` 边际限幅解挤规律）。
