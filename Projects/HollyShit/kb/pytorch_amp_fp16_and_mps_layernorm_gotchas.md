---
title: PyTorch CUDA AMP FP16/BF16 与 Apple MPS LayerNorm 数值陷阱与防护规范
description: CUDA AMP float16 (c10::Half) 对角线掩码/协方差溢出防护、bf16 自适应策略，以及 PyTorch 2.10
  Apple MPS 在冻结输入下 LayerNorm 反向未初始化显存垃圾值的标准规避范式。
date: '2026-11-11'
---

## 1. CUDA AMP `c10::Half` (`float16`) 数值安全铁律

在 PyTorch CUDA 训练中，若调用无 `dtype` 参数的 `torch.autocast(device_type="cuda", enabled=True)`，默认回退为 `torch.float16`（最大动态范围仅 `±65504`，最小正规数约 `6.1e-5`）：

1. **禁止硬编码 `-1e9` 掩码**：在相似度矩阵对角线掩码时，`s_masked.fill_diagonal_(-1e9)` 在 `float16` 张量上会直接触发 `RuntimeError: value cannot be converted to type c10::Half without overflow`。必须统一转为 `float32` 并使用 `float("-inf")`：
   ```python
   s_masked = s_consensus.detach().float().clone()
   s_masked.fill_diagonal_(float("-inf"))
   ```
2. **高维协方差、流形均匀度与球面投影强制退出 `autocast`**：
   - 在 `D=1024` 时，`||C_mix - I_D||_F^2` 累加 `1,048,576` 项，或未缩放前激活的 `sum(z^2)` 极易突破 `65504`；而 `eps=1e-8` 或单纯形归一化 `clamp(min=1e-8)` 在 `fp16` 下会下溢为 `0.0` 导致 `0/0 = NaN`。
   - 所有球面归一化（`project_to_sphere`）、中心化余弦矩阵、VICReg 协方差白化、InfoNCE logits 及 `logsumexp` 必须包裹在 `with torch.autocast(device_type=z.device.type, enabled=False):` 中并以 `.float()` 计算（仅让 `SensoryFuserCUDA`、`GodEncoderCUDA`、`MultiViewReconstructionHeadsCUDA` 的大型 `nn.Linear` 走 TensorCore 低精度 GEMM）。
   - 检查 `autocast` 状态时必须传入设备类型 `torch.is_autocast_enabled(x.device.type)`，不可无参调用（无参仅查询 `"cuda"`）。
3. **自适应混合精度策略 (`--mixed_precision auto`)**：
   - 在 Ampere/Ada/Hopper GPU（如 Colab L4 / A100，`torch.cuda.is_bf16_supported() == True`）上优先启用 `torch.bfloat16`（动态范围与 `fp32` 相同，且关闭 `GradScaler`）；仅在 T4 等不支持 `bf16` 的卡上使用 `torch.float16 + GradScaler`。

---

## 2. PyTorch 2.10 Apple MPS `native_layer_norm_backward` 未初始化显存陷阱

在 Apple Silicon (`device = mps`, PyTorch `2.10.0`) 上执行本地单测或微调时：
- 当 `nn.LayerNorm` 的输入张量 `x.requires_grad == False`（例如冻结的五师特征 `emb` 直接送入 `SenseAdapterCUDA.norm`）而 `LayerNorm` 自身参数 `weight/bias` 需要梯度（`output_mask = {false, true, true}`）时，`aten::native_layer_norm_backward` 存在底层算子缺陷，不会写入真实梯度，而是保留未初始化的 Metal 堆内存垃圾值（可能为 `0`、`500+` 甚至 `inf`），进而触发 `clip_grad_norm_` 将全模型有效更新压缩数百倍！
- **标准防护范式**：在接收冻结输入的 `LayerNorm` 入口处（仅限 `mps` 且 `torch.is_grad_enabled()` 时），挂载局部 leaf 视图强制走完整的三输出反向核（CUDA/CPU 零开销）：
  ```python
  if (
      x.device.type == "mps"
      and torch.is_grad_enabled()
      and not x.requires_grad
      and self.norm.weight.requires_grad
  ):
      x = x.detach().requires_grad_(True)
  ```
