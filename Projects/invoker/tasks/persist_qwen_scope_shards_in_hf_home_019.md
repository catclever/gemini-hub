---
id: persist_qwen_scope_shards_in_hf_home_019
title: 将 Qwen-Scope 流式 SAE 分片默认持久化缓存至 HF_HOME
status: completed
priority: medium
tags: []
session: conversation://80e15f0d-0a59-4212-b0b2-7aa8bd1e1e0a
---

# 将 Qwen-Scope 流式 SAE 分片默认持久化缓存至 HF_HOME

## 任务目标与背景
此前 `astrolabe/plate.py` 的 `load_and_calibrate_qwen_scope_shard` 每次都会通过 `tempfile.mkdtemp(prefix=...)` 在系统 `$TMPDIR`（`/var/folders/...`）下创建临时缓存目录并传给 `MLXSAEAdapter.from_pretrained(..., cache_dir=tmp_dir)`，随后由调用方（`zenith.py`、`conjunction.py`、`alidade.py`）在 `finally:` 块中 `shutil.rmtree(tmp_dir)` 销毁。这导致每次运行都绕过 `$HF_HOME` 重复下载 2.15 GB 的 `layer*.sae.pt` 分片（甚至单次 `alidade` 运行也会把 `L15` 下载两次）。

## 实施要点
- [astrolabe/plate.py](file:///Users/kael/workbench/magician/astrolabe/plate.py#L1214-L1258)：为 `load_and_calibrate_qwen_scope_shard` 新增可选参数 `cache_dir: Optional[Union[str, Path]] = None`，并将 `MLXSAEAdapter.from_pretrained` 改为默认传 `cache_dir=cache_dir`（默认 `None`，由 `huggingface_hub` 自动落盘至 `$HF_HOME/hub/` 持久化复用），同时保留独立的空 `tmp_dir` 仅用于兼容现有调用方的 `shutil.rmtree(tmp_dir)` 清理与 `sae_factory` 测试隔离。
- [astrolabe/tests/test_zenith.py](file:///Users/kael/workbench/magician/astrolabe/tests/test_zenith.py#L289-L331)：新增回归测试 `test_load_and_calibrate_qwen_scope_shard_persists_to_hf_home_and_protects_cache`，验证默认传入 `cache_dir=None` 且清理 `tmp_dir` 绝不波及外部 `$HF_HOME` 缓存目录。

## 验证结论
- **质量与功能验证**：`.venv/bin/pytest -q astrolabe/tests/test_zenith.py` -> `8 passed in 2.06s`（退出码 `0`）；已清理 `$TMPDIR/qwen_scope_L*` 残留临时目录。
- **交付与环境流向**：改动保留在本地工作区（`astrolabe/plate.py`、`astrolabe/tests/test_zenith.py`），待与 `#018` 统一核验提交；实时分片将直接持久化缓存于 `$HF_HOME`（`/Users/kael/Library/XDG/data/ai-models/HF/hub/`）。
