---
title: Colab 未挂载 `/content/drive` 静默写本地盘与 `runtime.unassign()` 毁权陷阱 (#064)
description: 'Graveyard #064: Why running os.makedirs(''/content/drive/...'') on an
  unmounted Colab runtime silently writes checkpoints to ephemeral container SSD,
  and why swallowing drive.flush_and_unmount() before runtime.unassign() permanently
  destroys weights; solved via assert_colab_drive_mounted(realpath) + HF Hub streaming/backup.'
date: '2026-11-12'
---

## 故障现象
Phase 0 v3 在 Colab NVIDIA L4 实例上训练至 `Step 12,020`（耗时约 8 小时），期间日志显示 `[Auto-Resume]` 曾成功在同一容器内恢复 `Step 980` 的 `latest_emergency` 检查点，且运行了末尾收尾单元格；但在实例释放后，Google Drive 云端（网页端全局搜索 `p0_v3_5models` 与 `manifold_stats.pt`）完全为空，全部检查点永久丢失。

## 两大复合根因
1. **未校验挂载点直接执行 `os.makedirs('/content/drive/...')`**：
   - 切换/重连至新分配的 L4 虚拟机后，Notebook 网页仍残留旧会话 Cell 1 的 `"Mounted at /content/drive"` 静态输出，但新容器内实际上并未重新运行 `drive.mount('/content/drive')`（`execution_count: null`）。
   - 随后执行的仓库初始化单元格与 `train_phase0_v3_cuda.py`（`save_phase0_v3_checkpoint`）未校验 `os.path.ismount('/content/drive')`，直接调用 `os.makedirs('/content/drive/MyDrive/hollyshit/checkpoints/p0_v3', exist_ok=True)`，导致 Linux 在 **Colab 容器本地临时 SSD** 上静默创建了普通文件夹 `/content/drive/MyDrive/...`。
2. **收尾单元格吞掉 `flush_and_unmount()` 异常后无条件执行 `runtime.unassign()`**：
   - 收尾单元格用 `try ... except Exception:` 捕获并吞掉了 `drive.flush_and_unmount()` 的报错（未挂载或当前 `cwd` 占用软链接），未中断执行流，5 秒后直接运行 `runtime.unassign()` 销毁虚拟机，导致容器临时盘内的全部权重被连根抹除。

## 铁律与防护方案
1. **硬门禁 `assert_colab_drive_mounted(target_path)`**：
   - 凡目标输出路径（含 `abspath` 与 `realpath` 软链接解析后）位于 `/content/drive` 下，在训练启动第 0 秒及每次写入 Checkpoint 前**必须**校验 `os.path.ismount('/content/drive')`（或 `/proc/mounts` 挂载表）。未挂载时立即抛出 `RuntimeError` 终止，严禁落入容器本地盘。
2. **安全刷盘与禁止盲目销毁实例**：
   - 调用 `drive.flush_and_unmount()` 前必须先 `os.chdir('/content')` 释放工作目录句柄；严禁在吞掉卸载异常后调用 `runtime.unassign()`。
3. **Hugging Face Hub 异地双活备份与 `hf_hub_download` 零冗余缓存**：
   - 支持可选 `--hf_ckpt_repo` 将关键权重异步直传 Hugging Face 仓库，消除 Google Drive FUSE 单点故障；使用 `hf_hub_download(..., local_dir=...)` 或同步清理真实 `realpath` blob，防止 `blobs/` 撑爆 `/content` 磁盘。
