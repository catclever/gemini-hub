---
id: env_security_and_dual_backend_core_001
title: 环境凭证脱敏、双后端核心适配层与跨端 SAE 加载切片器
status: completed
priority: high
tags:
- v2
- core
- security
- sae
session: conversation://a9bd6e70-9759-46e5-ac07-dc5b710a88bc
---

# 环境凭证脱敏、双后端核心适配层与跨端 SAE 加载切片器

## 任务目标与背景
1. 清理 pipeline/config.yaml 明文 API Key，升级 pipeline/libs/config_loader.py 与 llm_client.py 支持从环境变量 CARTRIDGE_LLM_API_KEY（及 .env）安全读取凭证，确保 .gitignore 覆盖 .env 与缓存临时文件。
2. 补齐根级 pyproject.toml，统一管理核心依赖及 Mac MLX / Colab CUDA 可选依赖组。
3. 实现对称双后端核心底座 pipeline/backends/{__init__,base,mlx_backend,torch_backend}.py（支持 --backend auto|mlx|torch；MLX 严格遵循 LayerType.__call__ / EmbedType.__call__ 类级 Monkey Patching；PyTorch 兼容 Qwen3.5 多模态外壳文本主干寻址、bf16/8bit/4bit 自适应加载与 forward hook）。
4. 实现跨端预训练 SAE 加载与切片器 pipeline/libs/sae_loader.py（支持加载官方 Qwen-Scope .pt 字典与 Gemma/社区 .safetensors/.npz，离线完成 TopK/JumpReLU 稀疏激活计算、折叠 -W_enc_slice @ b_dec 中心化偏置并导出纯 .safetensors 子字典切片）。
5. 在 Tests/test_core_v2.py 编写单元测试验证凭证加载、双后端张量/Hook 契约与 SAE 中心化折叠等价性（参考 kb/v2_dual_backend_architecture.md）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：执行 `uv run --no-sync python -m unittest Tests/test_core_v2.py -v`，`8/8 passed in 3.347s (exit code 0)`，实测通过凭证脱敏校验、`.env`/环境变量加载、`Qwen-Scope` `.pt` TopK 与转置 `Gemma Scope` `.safetensors/.npz` 子字典切片偏置折叠等价性（`< 1e-5`）及 `MLXBackend` / `TorchBackend` 双端保残差 Soft Clamping 数值一致性与类级 `__call__` 还原。
- **交付与环境流向**：原明文密钥已安全迁移至受 `.gitignore` 保护的本地 `.env`（权限 `0600`）并销毁 `config.bak.yaml`；双后端底座已合入 `pipeline/backends/` 与 `pipeline/libs/{config_loader,sae_loader,llm_client}.py`。
