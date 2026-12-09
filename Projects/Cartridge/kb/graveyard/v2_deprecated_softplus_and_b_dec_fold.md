---
title: Cartridge v2 旧协议反模式（全局 softplus 托底 / 错减 b_dec / 仅调 c_t 水位）
description: '记录 Cartridge v2 中已被 Invoker #005/#012 实证推翻的三条旧实现假设（盲减 b_dec、全局 softplus_floor、仅靠微弱
  c_t 留痕），防止回滚或重复踩坑。'
date: '2026-11-27'
---

# Graveyard Guard：Cartridge v2 旧协议三项已证伪假设

以下三条做法已在 Invoker `#005` 与 `#012` 实证实验中证伪，**禁止**在 `Cartridge v2.1` 代码中沿用或重新引入：

1. **禁止无条件前置扣减 `W_enc_slice @ b_dec` 或强行先验减 `b_dec`**
   - 实测误差：对 `apply_b_dec_to_input = False` 的母炉（如 Qwen3-8B L20 中文测试）强行执行减 `b_dec` 投影，会使 FVU 从 `0.4107` 恶化至 `0.9656`（完全失真）。
   - 正确做法：读取 `_config.json` 的 `apply_b_dec_to_input` 布尔开关按炉分流。

2. **禁止在逻辑/认知卡带中保留全局 `softplus_floor` 托底激活**
   - `softplus_floor` 会在非相关维度引入持续微弱正偏置，淹没高维稀疏门控的零点边界，并干扰 `Qwen-Scope` / `PP-MSAE` 的正交子空间净极性翻转（`-0.3 -> +0.3`）。

3. **禁止用「仅叠加微弱 `c_t` 残差水印」实现跨轮失忆后潜意识留痕（False Free Will v1）**
   - `#012` 实验 4 实证：`||c_t - c_base||_2` 遵循 `81.46 -> 29.33 -> 6.33 -> 0.0` 归零，因为 JumpReLU/门控层在 `pre < theta - bw` 处将其彻底截断。
   - 必须改用动态门槛敏化 `theta_t_j = theta_base_j - s_t * G_j`（`G_j = theta_base_j - q85_neutral_j`）。
