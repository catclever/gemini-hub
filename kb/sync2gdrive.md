---
name: sync2gdrive
description: "全局指令：通过单向 rclone 安全同步当前项目中的轻量文件到 Google Drive，或按需单向拉取指定云端产物到本地实体目录。"
---

# Command: /sync2gdrive
#cmd /sync2gdrive

## 功能说明
当用户输入 `/sync2gdrive` 或要求同步/拉取当前项目文件与 Google Drive 时触发。该指令默认通过独立的 Clash Verge 代理端口（`127.0.0.1:7891 -> 🫙 大水管`）调用本机 `rclone` 执行**单向传输**，绝不向 `~/Library/CloudStorage` 移动目录或建立软链接，从而彻底避免 macOS FileProvider / `DriveFS` 误触发按需下载和 7.6 倍断连重传放大。

## 执行 SOP

1. **确定同步方向与最小范围 (Minimize Scope)**
   - **上传（Push，默认）**：分析上下文选出最小、精确的相对路径（代码、Notebook、配置、小规模文本语料）。
   - **安全护栏（大文件/权重拦截）**：脚本默认拦截 `.pt` / `.pth` / `.ckpt` / `.safetensors` / `.bin` / `.gguf` / `.npy` / `.npz` / `.parquet` / 压缩包，以及单文件 `>= 50 MB` 或总量 `>= 100 MB` 的上传请求；大权重/数据集应在 Colab / PVE 端由 `colab-agent` 在 Google 内网直传。若确实需要从 Mac 强制上传大文件，才显式加 `--allow-large`。
   - **拉取（Pull）**：若只需把某个最终 `best` 权重或日志拉回 Mac 本地评测，使用 `pull` 子命令（或 `/Users/kael/Library/Scripts/gdrive-pull`）。默认自动跳过 `optimizer.pt` / `*.opt.pt` 节省 ~80% 流量，且直落本地实体目录。

2. **定位项目根目录 (Set CWD)**
   - 确认当前项目的工作区根目录（Workspace Root），**将该根目录作为 CWD**。脚本默认以 `$(basename "$PWD")` 作为云端目录名，若云端目录大小写不同（例如 `hollyshit`），传 `-p <云端项目名>` 覆盖。

3. **调用同步脚本 (Execute)**
   ```bash
   # 在项目根目录下执行：单向上传轻量目录/文件（自动走 127.0.0.1:7891 大水管）
   /Users/kael/Library/Scripts/sync2gdrive <相对路径1> [相对路径2...]

   # 指定云端项目名或预览
   /Users/kael/Library/Scripts/sync2gdrive -p hollyshit --dry-run notebooks/demo.ipynb

   # 从云端按需拉取单个目录/文件到本地实体目录（默认剔除 optimizer.pt，单流防放大）
   /Users/kael/Library/Scripts/gdrive-pull -p hollyshit checkpoints/p1_v3/charencoder_pt_v3_best
   ```

4. **常见问题与前置校验**
   - 若提示 `127.0.0.1:7891` 未监听：检查 Clash Verge 的 `listeners:` 中已启用 `gdrive-pipe-proxy`（`port: 7891, proxy: "🫙 大水管"`）并重载配置。
   - 若提示 Drive OAuth 过期或缺少 remote：在系统终端执行 `HTTPS_PROXY=http://127.0.0.1:7891 /opt/homebrew/bin/colab-gdrive-auth catclever --local-only` 完成本机授权。

5. **结果验证与反馈 (Verify & Report)**
   - 核对脚本输出的 Pre-flight 文件数/体积与 `rclone` 传输结果，向用户汇报已同步的云端路径或本地落盘路径（不建立任何软链接）。
