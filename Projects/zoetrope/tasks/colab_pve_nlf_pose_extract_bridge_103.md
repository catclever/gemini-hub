---
id: colab_pve_nlf_pose_extract_bridge_103
title: 接入 Mac 经 PVE CT 109 一键唤醒 Colab T4 NLF 55 骨高精度图生姿态桥接
status: completed
priority: high
tags:
- pose-extract
- colab
- pve
- 048
- '052'
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

# 接入 Mac 经 PVE CT 109 一键唤醒 Colab T4 NLF 55 骨高精度图生姿态桥接

## 任务目标与背景
复刻 #052 (pipeline/colab_3d_bridge.py) 的 PVE SSH 跳板一键唤醒 Colab GPU 模式，为 #048 图生姿态工坊接入高精度 55 骨 NLF (30 指骨) 按需 GPU 推理能力：

1. **新增 `pipeline/colab_pose_bridge.py` (`PveColabPoseProvider`, `provider_id="colab_pve"`)**：
   - 复用 `pipeline/colab_3d_bridge.py` 已验证原语（`_default_pg_subprocess_runner` 进程组超时 `os.killpg`、`parse_colab_usage_output`、`redact_colab_secrets`、`DEFAULT_ALLOWED_ACCOUNTS`、`DEFAULT_COLAB_ACCOUNT`、`DEFAULT_SSH_HOST`、`PVE_STAGING_ROOT`、`COLAB_AS_BIN`、`MAX_REEXEC_ATTEMPTS`）；
   - 配置解析支持同时读取环境变量与 `<root>/.env.local`：`ZOETROPE_COLAB_SSH_HOST`、`ZOETROPE_COLAB_ACCOUNT`（默认 `kaelina`，严守 `allowed_accounts` 白名单）、`ZOETROPE_COLAB_POSE_ENABLED`、`ZOETROPE_COLAB_POSE_GPU`（默认 `T4`）；
   - 严格遵循 `colab-usage` SOP：`new -s <session> --gpu T4` -> `status` -> `sleep 10` -> 仅切片 `[gdrive_<account>]` 上传至 `tmp/.drive_stage.conf` 并即删 PVE 切片 -> 上传 `colab/extract_pose_nlf.py` + 参考图 + 零凭据 `vm_runner.py` -> `REQUEST_TIMEOUT=60 colab-as <account> exec -s <session> --timeout 0 -f`（含 `google-colab-cli 0.8.0` 假断连 `sessions` 检查与最多 3 次重跑）-> PVE `rclone copy` 拉回 `<50 KB` `*_pose.json` 并 `scp` 至本地解析 -> `finally` 无条件 `stop` + `usage` 校验 `0.00/hr` & `Active assignments: 0` + 清理 `/root/colab_staging/_tasks/<task_id>`；
   - 严格零密钥泄露（所有异常/日志/telemetry 脱敏）。

2. **集成至 `pipeline/pose_extract.py`**：
   - `VALID_POSE_PROVIDERS` 新增 `"colab_pve"`，`POSE_STAGE_META` 新增 `provisioning_gpu` (12%) 与 `stopping_gpu` (42%)；
   - `get_status()` 返回 `colab_pve_configured`、`colab_ssh_host`、`colab_accounts`、`default_colab_account`、`colab_gpu_type` 及 `colab_pve` 提供器条目；
   - `auto` 路由优先级升级为：`remote_http` -> `colab_pve` -> `gemini_vlm` -> `local_preview`（未配置 PVE 时保持原有 `gemini_vlm`/`local_preview` 行为，零回归破坏）；
   - `dispatch_pose_extract_request`（multipart & JSON）、`submit_job` 与 `_run_job` 支持透传可选 `colab_account`、向 `colab_pve` 传递 `cancel_ev` / `on_stage` 回调，并在 `job["billing_telemetry"]` 与 `retarget_report["billing_telemetry"]` 持久化 GPU 回收遥测（成功/失败/取消均保留）。

3. **前端工作台升级（`web/index.html`、`web/pose_extract_controller.js`）**：
   - `#pose-extract-provider` 新增 `colab_pve` 选项（`Colab T4 高精度 NLF (PVE 一键唤醒)`）；
   - 新增严格配对 `<label for="pose-extract-colab-account">` 的 Colab 账号选择 `#pose-extract-colab-account`（默认 `kaelina`，仅在选 `colab_pve` 或 `auto` 命中 `colab_pve` 时展示，保持界面简洁）；
   - 当即将唤醒真实 Colab GPU（`colab_pve` 或 `auto` 且后端 `default_provider === "colab_pve"`）时，提交前弹出 `window.confirm` 提示约 45–90s / ~0.05–0.12 CU 及自动 0.00/hr 停机回收（支持 `options.skipConfirm` 便于自动化单测）；
   - 状态胶囊与结果栏展示 `🟢 Colab T4 高精度 NLF 就绪 (PVE: kaelina)` 及完成后翡翠绿 `🟢 GPU 已回收 (0.00/hr)` 遥测徽章；
   - 严守 `web/player.js` 46 exports、`window.ZoetropeStage` 34 冻结方法、100% `<label for>`、零重复 ID、零正 `tabindex`、零启动请求。

4. **全量单元测试与本机配置启用**：
   - 新增/扩展单测 `Tests/test_colab_pose_bridge_103.py`（全生命周期 mock、WS 假断重跑、取消/异常仍保证 `finally stop + usage 0.00/hr`、账号越权拦截、零密钥泄露、`.env.local` 配置解析）并回归 `Tests/test_image_to_pose_backend_048.py` 与 `Tests/test_image_to_pose_web_048.py` 全部通过；
   - 合并后在本机 `.env.local` 追加 `ZOETROPE_COLAB_SSH_HOST=Antigravity` 与 `ZOETROPE_COLAB_ACCOUNT=kaelina`。

参考知识文档：`~/.gemini/Projects/zoetrope/kb/zoetrope_image_to_pose_colab_048_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_colab_exotic_3d_wakeup_052_spec.md`、`~/.gemini/config/plugins/colab-agent/skills/colab-usage/SKILL.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验证（复用 `dev` 沙盒叠加态单次全量单测证据 + 本机配置校验）**：
   - 命令：`cd /Users/kael/.gemini/antigravity/brain/24a3023c-7f49-4b04-8c7c-f3247ebbb663/scratch/overlay_103 && PYTHONPATH=. /Users/kael/Projects/zoetrope/.venv/bin/python -m unittest -v Tests.test_colab_pose_bridge_103 Tests.test_image_to_pose_backend_048 Tests.test_image_to_pose_web_048`
   - 结果：`Ran 22 tests in 6.611s — OK`
     - `Tests.test_colab_pose_bridge_103`：**6/6 OK**（覆盖 7 步 `colab-usage` SOP 顺序、`manifest.json` 回退、`google-colab-cli 0.8.0` 假断连重试与 `Pruned` 中止、失败/取消 `finally stop + usage 0.00/hr` 回收、越权账号拦截零 SSH、密钥脱敏、`.env.local` 解析、50 骨/30 指骨端到端入库 + `billing_telemetry`、REST 中途取消保留 `cancelled`）。
     - `Tests.test_image_to_pose_backend_048`：**9/9 OK**（含 `#102` `target_preset` 与 `prompt_hint` 回归全绿）。
     - `Tests.test_image_to_pose_web_048`：**7/7 OK**（含 `node --check`、全量 `<label for>` 与零重复 ID、46 exports / 34 冻结 `ZoetropeStage` API / 零启动加载、`colab_pve` `window.confirm` CU 门控、`colab_account` FormData、`🟢 GPU 已回收 (0.00/hr)` 徽章）。
   - 本机 `.env.local` 启用核验：`resolve_colab_pose_config(Path('.'))` 返回 `{'configured': True, 'ssh_host': 'Antigravity', 'accounts': ['kaelina', 'catclever'], 'default_account': 'kaelina', 'gpu_type': 'T4', 'zero_secrets': True}`。
2. **交付痕迹**：
   - `merger` 已逐字节校验完成 6 份文件合入与 `_task_103` 零残留清理（4 个既有文件备份至 `.bak_103.<ext>` 未覆盖 `#102` 备份；新增 `pipeline/colab_pose_bridge.py` 与 `Tests/test_colab_pose_bridge_103.py`）；
   - 本机 `/Users/kael/Projects/zoetrope/.env.local` 已安全追加 `ZOETROPE_COLAB_SSH_HOST=Antigravity` 与 `ZOETROPE_COLAB_ACCOUNT=kaelina`（保留 `GEMINI_API_KEY` 未动）；
   - 当前移入 `in_review`，与 `#102` 一并待用户实机联调验收后清理备份并结项。

### 实机 Tesla T4 全链路联调补充记录（2026-12-30）
- **实机捕获并修复 3 项真机契约缺陷**（`pipeline/colab_pose_bridge.py` + `Tests/test_colab_pose_bridge_103.py`，沙盒单测 **23/23 OK** in `6.704s`）：
  1. Colab Jupyter Contents API 上传根为 `/`，修复为上传 `content/...` 并在 `vm_runner.py` 增设 `/content` 与 `/` 双路径兜底；
  2. `vm_runner.py` 改用 `subprocess.Popen` 将 NLF stdout/stderr 实时转发至 IPython `sys.stdout`；
  3. 增设 `COLAB_POSE_OK` / `COLAB_POSE_FAILED` 哨兵校验，拦截 `google-colab-cli 0.8.0` 远端抛错却返回 `rc=0` 的静默假成功。
- **两套纯静态姿态真实 T4 端到端入库实测（经 `http://127.0.0.1:18090/api/pose-extract/jobs`）**：
  1. **`跪撑回眸` (`floor_kneel_lookback`, `pose_557b2bce1c2b`)**：`99.32s`、`colab_pve`、`kaelina_curvy` 碰撞体命中（`max_penetration_after_m=0.0`）、`49` 骨、`frame_count=2 / loop=false`、接地校正 `-608.5 mm`（误差 `0.0 mm`）、GPU 回收 `usage_rate_hr=0.0 / active_assignments=0 / reclaimed_ok=true`。
  2. **`曲膝捧读` (`floor_reading_sit`, `pose_e9a57d69bdc2`)**：`105.28s`、`colab_pve`、`kaelina_curvy` 碰撞体命中（`max_penetration_after_m=0.0`）、`50` 骨、`frame_count=2 / loop=false`、接地校正 `-719.2 mm`（误差 `0.0 mm`）、GPU 回收 `usage_rate_hr=0.0 / active_assignments=0 / reclaimed_ok=true`。
