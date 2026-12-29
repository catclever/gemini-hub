---
name: colab-usage
description: "全局知识：Google Colab CLI (CT 109 Antigravity 开发节点) 远程调度、防 100 秒回收保活架构、Headless rclone 同步、多账号隔离、冷启动温重试与网络/算力故障排查 SOP。"
---

# Google Colab 全局使用与避坑指南 (PVE-Resident Playbook)

本知识库适用于**所有**需要通过 PVE CT 109 (`Antigravity` 开发节点) 调度 Google Colab Pro+ GPU/TPU 进行长时训练或实验的任务，独立于具体项目。*(注意：网络挂载如 `rclone-tianyi.service` 与宿主机存储请直连 `ssh pve` `172.16.51.100`，不要走 CT 109 `ssh Antigravity`。)*

---

## 一、 架构定位、默认 PVE 路由与账号隔离

1. **默认全程经由 CT 109 (`Antigravity`, `ssh Antigravity`) 运行（免疫 Mac 休眠）**：
   - `colab` 子代理默认就是通过 PVE 运行的双轨架构：
     - **Track 1（单步工具透传）**：所有 `colab_*` MCP 工具由 Mac 经 SSH 路由至 PVE 上的 `/usr/local/bin/colab-as` 执行（会话与 OAuth 凭证均以 PVE 为唯一真相源）。
     - **Track 2（PVE 常驻自治 Worker，`colab_pve_dispatch`）**：长时实验与训练的默认模式，直接在 PVE 的 Zellij 会话中拉起独立 `agy` Worker，Mac 休眠/合盖完全不影响执行。
2. **冷启动 Schema 竞态处理（严禁修改 `colab.md` 的 `tools:`）**：
   - `colab-agent` 插件本身**没有**漏配权限，**严禁**修改 `agents/colab.md` 的 frontmatter `tools:` 去手动添加 `call_mcp_tool`。
   - 若刚重启 Antigravity / 首次生成 MCP Schema 时，首个 `colab` 子代理因冷启动竞态未绑定到 27 个 `colab_*` 工具，直接 `kill` 该实例并**重新拉起一次温 `colab` 子代理**即可正常拿到全部 27 个工具，且无权限弹窗阻塞。
3. **多账号显式隔离（严禁盲用 `default`）**：
   - 先查账号与额度：`colab-as --list`、`colab-as <account> usage`、`colab-as <account> sessions`。
   - 必须显式指定目标账号（如 `colab_account="catclever"` 或 `colab-as catclever ...`），对应独立的 `rclone` 远端（如 `gdrive_catclever`、`gdrive_kaelina`），禁止多任务共享同一 profile 引发 `sessions.json.lock` 竞争。
4. **PVE 目录卫生**：
   - 托管脚本、切片配置与产物统一放在 `/root/colab_staging/_tasks/<task_id>/`（或项目受控目录），严禁散落在裸 `/root/` 或 `/tmp/`。

---

## 二、 铁律：Colab 保活与 2026-12-17 二分实测真凶（`rclone` 内置共享 `client_id` 触发 ~49–63s 容器销毁，已通过自建 `client_id` 实测根治）

> **受控二分实验铁证（2026-12-17，`catclever` 纯 CPU、`--timeout 0 -f`、`15s` 心跳）**：
> | 对照组 | 执行内容 | 结果 | 耗时 |
> | :--- | :--- | :--- | :--- |
> | `probe_bare_cpu` | 纯 CPU（无 `rclone`/无 `pip`/无 `git`/无 HF） | **PASS (`12/12`, `EXEC_RC=0`)** | 存活 **`3m23s`** |
> | `probe_bisect_cpu` | `rclone install.sh` + `rclone lsd gdrive_catclever:`（共享 `client_id`） | **KILLED (`Pruned`)** | **`68s`** 被销毁 |
> | `probe_micro_cpu` Sub-A | **仅** `curl -fsSL https://rclone.org/install.sh \| bash` | **PASS (`6/6`)** | 存活 **`94s`** |
> | `probe_micro_cpu` Sub-B | 移入 `rclone.conf`（共享 `client_id`）+ `rclone lsd gdrive_catclever:hollyshit/data` | **KILLED (`Pruned`)** | **`49–63s`** 被销毁 |
> | `probe_custom_cid_cpu` | 同一 `rclone v1.76.1`、同一 `/root/.config/rclone/rclone.conf`、同一 `rclone lsd gdrive_catclever:hollyshit/data`，**仅换成自建 GCP `client_id` (`842280078870-knp7...`)** | **PASS (`12/12`, `EXEC_RC=0`, `RC=0` in `0.97s`, 无共享提示)** | `lsd` 后存活 **`193.3s`**（总生命周期 >3.5 分钟，`0.00 CU`） |
>
> **最终破局结论（2026-12-17 完整闭环，已实测彻底攻克）**：
> 1. **第一层 · 共享 `client_id` 销毁（已修）**：换用用户自建 GCP Desktop App `client_id` 后，`probe_custom_cid_cpu`（`usw4c0`, `3.5m`）、`holly_cot_v6_cpu_v3`（`usw1c5`, **`50m`**, 上传 `267 MB`）及 `probe_l4_rclone`（`ut-ass1a1`, L4 + `rclone lsd`, `193s`）均零告警通过。
> 2. **第二层 · `google-colab-cli 0.8.0` 假断连（已修）**：`probe_l4_pull`（`ase1b1`）在用户脚本未执行前即于 `os.chdir('/content')` 报 `Connection was lost.` 并挂起 `4m11s`，但 `stop` 仍返回 `Session terminated.`（`0.13 CU`）；通过 `REQUEST_TIMEOUT=60` + 断连后仅杀本地客户端转 Drive 被动盯盘 / 同机重连解决。
> 3. **第三层 · Colab GPU 禁止 `rclone` 二进制大流量拉取（2026-12-17 实锤根治！）**：
>    - 即使已用自建 `client_id`、且完全对齐 `#098`（零 `pip`、仅拉 5 文件 P1、`64M` chunk、`sleep(2)` 间隔），**`5/5`** 在 L4 上跑 `rclone copy/copyto` 拉百 MB~GB 级数据的任务均在 **`74–110s` 被服务端真销毁**（`ut-ass1a0`×2、`ase1b0`、`ass1a1`、`asso1c0`，`0.00 CU`）；
>    - **终极解法（`probe_l4_pydrive` 实测 `PASS`）**：**Colab GPU VM 内彻底不安装、不运行 `rclone` 二进制**，直接用纯 Python `requests` 复用用户自建 GCP OAuth 凭证调用官方 **Google Drive REST API v3**（`oauth2.googleapis.com/token` + `drive/v3/files/{id}?alt=media` + 32 MiB Resumable Upload，45 分钟主动刷新 `access_token`）。实测在 `gpu-l4-s-ase1b0` 上拉齐全部 **`1,534.4 MB`（最高 `60.9 MB/s`）后稳扛 `180s` 心跳（总计 `247.9s` / `EXEC_WALL_S=250`, `12/12`, `EXEC_RC=0`）**！`rclone` 仅保留在 **CT 109 (`Antigravity`) 与 Mac** 侧做被动监控和日常同步（宿主机级 `rclone` 挂载如 `rclone-tianyi.service` 则位于 `ssh pve`）。

### 通用执行规范（仍建议遵守）

1. **VM 内任务在 Jupyter 主内核前台阻塞运行**：
   - 使用 `--timeout 0` 让 `colab exec` 直接阻塞执行主驱动/训练脚本（`PYTHONUNBUFFERED=1` / `python3 -u`）：
     ```bash
     colab-as <account> exec -s <session> --timeout 0 -f /path/to/vm_runner.py > "$ATTEMPT_LOG" 2>&1 &
     ```
2. **零侵入外部监控与就绪等待 (`new -> status -> sleep 10 -> upload -> exec`)**：
   - 存活探测仅用轻量控制面接口：每 `120s` 查 `colab-as <account> sessions`（须连续两次确认 `GONE` 才判掉线），每 `300s` 最多一次 `status -s <session>`。
   - `colab-cli 0.8.0` 语法：`new` 用 `-s`/`--session`；`exec` 只接收 `-f/--file`。
   - `colab new` 分配成功后，先 `status -s <session>` 并 **`sleep 10`** 等待容器就绪；若对 `colab new` 包超时，必须按进程组（`os.killpg`/`SIGKILL`）强杀防孤儿泄漏。
4. **WebSocket 假断连防误杀铁律（2026-12-17 实测抓现行）**：
   - `google-colab-cli 0.8.0` 默认 `REQUEST_TIMEOUT=10s`（冷启动 GPU 握手易超时），且 `jupyter-kernel-client 0.9.0` 的前台 WebSocket 易在 `os.chdir('/content')` 或执行中途报 `RuntimeError: Connection was lost.` 并在退出时挂死数分钟。
   - **重要真相（`probe_l4_pull` 实锤）**：报 `Connection was lost.` **不等于** Google 回收了 VM！由于 `colab-cli` 已设置 `self._kernel_client._own_kernel = False`，断开甚至强杀本地 `colab exec` 客户端均**不会**中断远端内核（`probe_l4_pull` 断连挂起 `4m11s` 后调 `stop` 仍返回 `Session terminated.`）。
   - **标准防御三件套**：
     1. 所有 `colab-as exec` 显式注入 `REQUEST_TIMEOUT=60`；
     2. VM 内脚本完成 `setup_rclone()` 后**立即启动后台日志同步线程**（每 `30s` 推 `run.log` 至 Drive），确保断连后仍可观测；
     3. 宿主机守护脚本捕获 `Connection was lost.` 时**严禁直接弃机重启**：先只 `kill -9` 卡死的本地客户端 → 查 `sessions`：① 若 VM 在线且已打印 `BOOT`，转入 **Drive 日志被动盯盘**直到 `DONE`/`FAILED`/`2× GONE`/15m 无更新；② 若在握手阶段（`BOOT` 前）断连且 VM 在线，直接复用同一台 GPU 重连 `exec`（最多 3 次）。
   - **注意区分**：若 `Connection was lost.` 紧跟 `Pruned 1 stale local session(s).` 且 `sessions` 为空，才说明服务端确实销毁了容器（如此前共享 `client_id` 触发 `49–63s` 回收）。

---

## 三、 Headless Google Drive（GPU 零 `rclone` 纯 Python REST v3 铁律）、安全与依赖

1. **严禁在无头 CLI 中使用 `google.colab.drive.mount`（#064）**：
   - 无头 CLI 环境下易受多账号 `authuser=0` 冲突、TTY 阻塞与 DriveFS 404 影响（仅 Colab 网页版交互式 Notebook 可配合 `assert_colab_drive_mounted` 硬门禁使用 `drive.mount`）。
2. **GPU 容器严禁安装/运行 `rclone` 二进制拉大文件 → 统一用纯 Python Drive REST v3（2026-12-17 铁律）**：
   - **分工原则**：
     - **Colab GPU VM 内（核心）**：**不装 `rclone`、不碰 `/root/.config/rclone`**！直接复用 PVE 切片上传的 `[gdrive_<account>]`（必须含自建 GCP `client_id` + `client_secret` + `refresh_token`），用纯 Python `requests` 直调官方 Google Drive REST API v3：
       - 下行：`GET /drive/v3/files/{id}?alt=media` 流式拉取到 `/content/...`（实测达 `60–94 MB/s`，拉 `1.53 GB` 零回收）；
       - 上行：`POST/PATCH /upload/drive/v3/files?uploadType=resumable`（`32 MiB` 分片原地更新 `resume_*.pt` / `.safetensors` / `run.log`，不产生重复文件）；
       - 长训保活：**每 45 分钟主动用 `refresh_token` 换新 `access_token`**（并遇 `401` 自动重刷一次）。
     - **CT 109 (`Antigravity`) / Mac / 纯 CPU 轻量任务**：可继续使用自建 `client_id` 的 `rclone` 做被动监控（`rclone ls`、`rclone cat`）与日常同步。
3. **最小权限凭据切片 + 正确上传落点（严禁密钥进 `exec` 历史）**：
   - 在 PVE 上从 `/root/.config/rclone/rclone.conf` **仅切片目标账号的 `[gdrive_<account>]` 段**（`0600` 临时文件），经 `colab-as <account> upload -s <session> <slice_file> tmp/.drive_stage.conf`（兼容 `tmp/.rclone_stage.conf`）上传，上传后立刻删除 PVE 临时切片；
   - **关键路径事实**：Jupyter Contents API 的根目录为 `/`，因此上传到 `tmp/.drive_stage.conf` 在 VM 内实际落点为 **`/tmp/.drive_stage.conf`**（兼容检索 `/tmp/.drive_stage*`、`/content/tmp/.drive_stage*`、`/tmp/.rclone_stage*`），VM 内读入内存后**立即 `os.remove()` 删除暂存文件**；
   - **安全铁律**：**严禁**把 `rclone.conf` token 或 `client_secret` 明文或 base64 写进 `colab exec` 执行脚本里（`google-colab-cli` 会原样把 `exec` 载荷落盘到历史日志）。
4. **Mode A 本地盘训练 + 增量同步抗 24h 回收**：
   - 将冻结权重与语料拉到 `/content/...` 本地 NVMe 上训练（并按 `#098` 对 `P1` 等大目录精确筛选必要文件，避免多拉冗余副本）；训练中由 VM 内同步线程每 `30s` 将 `resume_*.pt` / `.safetensors` / `run.log` 增量推回 Drive，并开启 `--auto_resume`。
5. **Python 依赖安装注意点**：
   - 仅在 `importlib.util.find_spec` 缺失时再 `pip install`，不要在每次 GPU 启动时无脑装无关大包（如正式训练无需 `datasets`/`huggingface_hub`）；Colab 预装 `cudf` 常锁死 `pyarrow<24`，**严禁无脑 `--upgrade pyarrow`**。

---

## 四、 网络故障定位与成本风控

1. **流量路径认知（代理不背大流量）**：
   - HF 数据集下载、Google Drive 权重拉取与检查点回传均在 **Colab 云端 VM 内直连完成**，不消耗 PVE 代理流量；PVE 代理仅承载极小的控制面报文，应始终使用稳定主力节点。
2. **三类常见失败的秒级判别**：
   - **`SSLEOFError (UNEXPECTED_EOF_WHILE_READING)` / `oauth2.googleapis.com` 失败 / `rclone` 60s 超时**：PVE 出站代理节点 TLS 断流（需切回稳定节点）。
   - **`GET /tun/m/assign` `200 OK`（~400–700ms），随后 `POST /tun/m/assign` ~30s 返回 `503 Service Unavailable`** 且无 `403/429`：网络与账号正常，但该代理区域对应的 Colab GPU 机房池（如高峰期 `asia-east1`/`asia-southeast1`）暂时满载；换低峰区域节点或放开备选卡型可解。
   - **开机 `64–113 秒` 内报 `404 Not Found` / `Kernel not found`**：触发后台脱离内核 + 高频短轮询回收陷阱，立即检查是否严格遵守第二章“主内核前台 `--timeout 0` 执行”。
3. **停机审计与 CU 归零**：
   - 完成任务并校验 Drive 产物完整后，必须调用 `colab-as <account> stop -s <session>` 并通过 `colab-as <account> usage` 确认 `Usage rate: 0.00/hr`、`Active assignments: 0`。
