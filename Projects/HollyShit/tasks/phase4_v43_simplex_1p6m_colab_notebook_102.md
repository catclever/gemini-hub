---
id: phase4_v43_simplex_1p6m_colab_notebook_102
title: 落地 Phase 4 v4.3-1.6M 正式 Colab Notebook 并同步云端
status: completed
priority: medium
tags:
- phase4
- colab
- notebook
- packaging
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# 落地 Phase 4 v4.3-1.6M 正式 Colab Notebook 并同步云端

## 任务目标与背景
将已毕业封板的 #098 (Phase 4 v4.3-1.6M 纯 `z_god` 8000 维概率单纯形左脑) 完整 Colab 流水线整理落地为标准 Notebook `notebooks/HollyShit_Phase4_v43_Simplex_1p6M.ipynb`，并同步推送至 GitHub 与 Google Drive `Colab Notebooks/` 目录。

## 实施要点
- `Cell 0`：#098 Step-100k 毕业指标与 #097 / #091 对照说明。
- `Cell 1-2`：`#064` Google Drive 挂载守卫（`os.path.ismount`、`realpath`、`assert_colab_drive_mounted`）、GPU 档位自动分档（A100 256×1 / L4 128×2 / T4 64×4）、仓库拉取与 `training/core` 子模块初始化。
- `Cell 3`：#098 生产配置（`SAVE_EVERY=3000`、`SKIP_IF_DONE=True` 防止误重训）、`_resolve_phase1_v3_ckpt_dir` 兼容 P1-v3 目录（`charencoder_pt_v3_best/`）与 `.pt` 单文件、NVMe 原子 staging（`omni_knowledge_corpus.jsonl` / `corpus_planb_50k.jsonl`）与已有 Drive 输出回填。
- `Cell 4`：子进程训练 + 30 秒后台守护线程原子 `.tmp -> os.replace` 回写 Google Drive。
- `Cell 5-7`：战报对比（支持 `phase4_v43_1p6m_report.json`、`eval_step_*.json` 与 `_config.json` 回退）、SafeTensors 键值与有限性审计 + 可选 HuggingFace Hub 镜像（`mirror_checkpoint_to_hf_hub`）、多拍推理实时预览。
- `Cell 8`：无吞异常阻塞式 `os.sync()` + `drive.flush_and_unmount()`，严格门控 `AUTO_UNASSIGN_ON_FINISH` 仅在 `flush_ok=True` 时触发 `runtime.unassign()`。

## 交付验收清单
- [x] 创建 `notebooks/HollyShit_Phase4_v43_Simplex_1p6M.ipynb`（9 cells，纯 Python 无 IPython magic）
- [x] 本地语法、33 项 CLI 参数匹配、`Cell 1/5/6` 实跑及 `.safetensors` 严格加载验收
- [x] 隔离提交并推送至 `catclever/HollyShit` `main`
- [x] 同步一份至 Google Drive `Colab Notebooks/HollyShit_Phase4_v43_Simplex_1p6M.ipynb`

## 验证结论
1. **质量验证**：
   - `.venv/bin/python` 校验 `nbformat == 4`、9 个 cell 全部 `ast.parse` + `compile(..., "exec")` 通过且零 `%`/`!` magic，Cell 4 全部 33 个 CLI 参数通过 `training.train_phase4_v43_simplex_1p6m_cuda.build_arg_parser()` 校验。
   - 在本地实际执行 `Cell 1`、`Cell 5`、`Cell 6`：Cell 5 成功解析 `checkpoints/p4_v43_simplex_1p6m/phase4_v43_simplex_1p6m_config.json` 并输出 Scorecard `GO`；Cell 6 验证 `phase4_v43_simplex_1p6m.safetensors`（`290,949,380` bytes，共 272 个有限张量，`stabilize_bf16=True`、`steps=100000`、`num_sem_slots=0`）。
   - 验证 `_is_valid_phase1_v3_ckpt_dir('checkpoints/p1_v3/charencoder_pt_v3_best') -> (True, 50745)` 与 `SimplexFlowBrocaV43` / `AnchorV4ChunkLengthPredictor` `strict=True` 权重加载通过（`SAFETENSORS_STRICT_LOAD_OK`）。
2. **交付落盘**：
   - GitHub `catclever/HollyShit` `main` 单文件隔离提交 `6a125b84740d66591ac1decae7828d36507200fa`（`1 file changed, 808 insertions(+)`，`git ls-remote origin refs/heads/main` 已校验，并发 Phase 5 本地修改完全未触动）。
   - Google Drive `rclone lsl "gdrive_catclever:Colab Notebooks/HollyShit_Phase4_v43_Simplex_1p6M.ipynb"` 核验落盘（`38916` bytes，`2026-12-12 16:10:50.446000000`），PVE `/tmp` 暂存文件已清理。
