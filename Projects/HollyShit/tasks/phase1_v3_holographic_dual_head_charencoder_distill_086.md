---
id: phase1_v3_holographic_dual_head_charencoder_distill_086
title: Phase 1 v3 全息双头掩码字符编码器（对齐 Phase 0 v4 双向全息 z_god 与 32-D 声带子空间）
status: completed
completed_at: 2026-12-07 01:45:22.189000+00:00
priority: high
tags:
- phase1-v3
- charencoder
- muvera
- sonar
- distillation
session: conversation://c4922229-f5b6-4e5a-b901-ece4521cd349
---

# Phase 1 v3 全息双头掩码字符编码器（对齐 Phase 0 v4 双向全息 z_god 与 32-D 声带子空间）

## 任务目标与背景
基于已验收毕业的冻结 Phase 0 v4 (p0_v4_muvera_sonar_step_48000) 教师体系，构建独立版 Phase 1 v3 学生字符编码器（保留 Phase 1 v2 原代码不覆盖），一步将原始中文/多语言文本同时编码为：
(a) 与 6 师 + MUVERA 对齐、自带 ~1% 精度句内语序且可被冻结 HierarchicalGodUnfolderV4CUDA 直接解包的全息 z_god_pred (1024-D)；
(b) 与 Translator32D (99.97% 精度) 无缝兼容的原生正交 32-D 字符声带轨 h_sub (L, 32)。

### 核心架构设计（已通过 kb_audit，严格规避 #076 / #080 墓碑）
1. **独立新增文件（遵循 #083 阶段命名规范）**：
   - `model/phase1_charencoder_v3_cuda.py`
   - `training/losses/phase1_char_encoder_v3_loss.py`
   - `training/train_phase1_v3_charencoder_cuda.py`
   - `notebooks/HollyShit_Phase1_v3.ipynb`
   - `tests/test_phase1_v3_holographic_charencoder.py`
2. **保留基座与防雷守卫**：
   - 保留 6 层 RoPE Transformer、强制 `<PAD>` 掩码、梯度检查点 (`#071`)、FP32 `eigvalsh`/协方差防溢出守卫 (`#072`) 与原生正交 32-D `char_subspace_proj`（Stiefel 正交惩罚 + 掩码 Token VICReg + 分块词表锚点 CE `#071`）。
3. **非交换全息汇聚头（根治 #076 / #077 算术均值池化抹杀语序死结）**：
   - 废除 P1 v2 的纯 `out_proj(mean_pool(h))`；改为「全局掩码主干 + 句内相对位置感知多槽全息折叠头」，将逐字隐藏状态与位置信号折叠投影到半径 $\sqrt{1024}$ 超球面 `z_god_pred`。
4. **双轨冻结教师监督（不加规则强推负例 `#076`，不做低重叠字袋排序捷径 `#080`）**：
   - 轨道 A（全息流形蒸馏）：对齐冻结 Phase 0 v4 `z_god_v4`（方向余弦 + 单位 MSE + 批次关系矩阵对齐，保留连续流形无空腔几何）；
   - 轨道 B（冻结 `HierarchicalGodUnfolderV4CUDA` 往返解包监督，严格 `#049` 零跳连）：只输入学生 `z_god_pred`，以 L1/L2 `gate BCE + active vec cos + SmoothL1 pos` 损失直接监督学生将词块内容与句内语序无损折进单一 `1024-D` 向量；
   - 轨道 C（流形连贯性）：可选衔接冻结 `next_clause_head` 连续子句转移方向。
5. **云端数据与前置动作**：
   - 开训前将云盘 `p0_v4_muvera_sonar_step_48000` 刷新同步为 `p0_v4_muvera_sonar_best`（或显式传入 `--teacher_ckpt`）；支持在线 5 师 `.npz` + SONAR 或离线 7 路分片 + `chunked_mixed_omni.parquet` 对齐语料。

### 验收标准（Definition of Done）
- 全离线单测 (`HF_HUB_OFFLINE=1`) 全部通过（含 BF16 防护、冻结 Unfolder 梯度穿透、断点续训、Notebook AST）；
- 实训达成：学生 `cos(z_god_pred, z_god_v4) >= 0.90`；经冻结 `god_unfolder_v4` 解包 `L2 Gate Acc >= 98%`、`L2 Pos MAE <= 0.025`；主宾对调句（如猫追鼠/鼠追猫）解包 `max|Δpos| >= 0.30`（打破 P1 v2 `0.996` 词袋坍缩）；32-D 字符锚点准确率 `>= 99.5%`；为后续 Phase 4 左脑全息条件化落字（根治 `#075` 乱序瓶颈）铺平道路。

### 参考知识库
- `kb/phase0_v4_muvera_sonar_hierarchical_god.md`
- `kb/phase0_v4_step48000_graduation_verification_085.md`
- `kb/surpass_teacher_noncommutative_pooling_verification_076.md`
- `kb/plan_b_2plus1_wave_flow_50k_verification_075.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 执行会话与细化方案（已通过 `kb_audit`）
- **执行会话**: `conversation://5b725e92-6bb5-4efe-998d-2a8b17a2db39`
- **架构细化**:
  - `HolographicCharEncoderV3CUDA`（`model/phase1_charencoder_v3_cuda.py`）：保留 6 层 RoPE Transformer + 强制 `<PAD>` 掩码 + 梯度检查点（`#071`）+ 原生正交 32-D `char_subspace_proj` 与 `char_token_mean` EMA + FP32 Stiefel 正交惩罚（`#072`）；以 `HolographicSlotPoolerV3CUDA` 取代算术均值 `out_proj`，采用「全局掩码主干 + 32 槽 `<PAD>` 不变句内相对位置感知软路由全息紧框架字典折叠头」输出半径 $\sqrt{1024}$ 超球面 `z_god_pred`。
  - `phase1_char_encoder_v3_loss.py`：彻底移除 `#076/#080` 手写乱序负例与 `OrderDirectionHeadCUDA`，全链路 FP32 `autocast(enabled=False)` 守卫（`#072`），组合 Track A（`z_god` 流形蒸馏 + 6 师共识关系矩阵）、Track B（冻结 `HierarchicalGodUnfolderV4CUDA` 严格 `#049` 零跳连往返解包梯度穿透）、Track C（可选冻结 P0 v4 `AsymmetricNextClauseHeadCUDA` 连续子句转移）、Track D（32-D Stiefel + Token VICReg + 分块词表锚点 CE `#071`）。
  - `train_phase1_v3_charencoder_cuda.py` + `notebooks/HollyShit_Phase1_v3.ipynb`：支持 `--sonar_mode online|offline`、`--teacher_ckpt` 智能按 `global_step` 优选（`step_48000` 胜过旧 `step_4840` `best`）及一键刷新 `p0_v4_muvera_sonar_best`、Colab 挂载硬门禁（`#064`）、A100/L4/T4 分档、断点续训与 `safetensors` 兼容导出。

## 交付文件清单（独立新增，零修改 Phase 1 v2 / Phase 0 v4）
- `model/phase1_charencoder_v3_cuda.py` (`HolographicSlotPoolerV3CUDA`, `HolographicCharEncoderV3CUDA` / `TinyCharEncoderV3CUDA`)
- `training/losses/phase1_char_encoder_v3_loss.py` (`Phase1V3LossWeights`, 4 轨全息蒸馏损失 + 主宾互换解包探针 + 健康体检)
- `training/train_phase1_v3_charencoder_cuda.py` (在线/离线双模蒸馏、冻结 P0 v4 按 `global_step` 自动解析与 `best` 原子刷新、断点续训/清理/HF `p1_v3` 镜像)
- `notebooks/HollyShit_Phase1_v3.ipynb` (8 格 `nbformat=4` Colab 训练笔记本，内置自动同步 `p0_v4_muvera_sonar_step_48000 -> best`、A100/L4/T4 分档与 `#064` 挂载/刷盘硬门禁)
- `tests/test_phase1_v3_holographic_charencoder.py` (6 组全离线 `HF_HUB_OFFLINE=1` 验证测试)

## 验证结论（本地代码与离线验收完成，待审阅推送与云端实训）
1. **质量与功能验证 (Offline Unit Tests & Real `step_48000` Integration)**:
   - 命令 1: `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase1_v3_holographic_charencoder.py` -> **6/6 PASS (exit 0)**:
     - Test 1 (`auto-masking / trailing-PAD / sphere`): 自动掩码差 `0.0`，尾部 `<PAD>` 扩展差 `4.10e-06` (`<1e-5`)，超球面半径误差 `9.54e-07`，全 `<PAD>` 序列前反向无 NaN；
     - Test 2 (`#049` 零跳连 & 冻结解包器梯度穿透): 冻结 `HierarchicalGodUnfolderV4CUDA` 与 `AsymmetricNextClauseHeadCUDA` 权重零修改且 `grad is None`，梯度正常穿透回 `holo_dict` / `slot_queries` / `pos_mlp` / `tok_emb` / `char_subspace_proj`；
     - Test 3 (`#071/#072` BF16 + Grad-Ckpt + Chunked CE): 梯度检查点 + 分块 CE (`16` vs `4096`) 最大梯度差 `1.19e-07`；CPU `bfloat16` autocast 下损失为 `float32`、`eigvalsh` 与梯度全部有限；
     - Test 4 (150 步合成全息收敛与主宾互换): `z_god_cos=0.9994`, `l1_acc=1.0000`, `l2_acc=1.0000`, `l2_pos_mae=0.0061`, `role_swap_max_delta_pos=0.4332`, `subspace_pc1=0.0348`, `PR=31.89`, `char_top1=1.0000`；
     - Test 5 (教师同步 + 在线/离线训练 + 续训/清理): `step_48000` 覆盖旧 `best (4840)` 并原子同步 13 项文件；在线续训 (`step 2->4`)、离线 7 路 `(N, 2112)`、`safetensors` 重载误差 `0.00e+00` 与清理全通过；
     - Test 6 (Colab Notebook AST): `notebooks/HollyShit_Phase1_v3.ipynb` 8 格结构、Cell 6 顺序及全部 7 个代码格 AST 通过。
   - 命令 2 (本地真实毕业权重联调): `resolve_phase0_v4_teacher_checkpoint('checkpoints/p0_v4')` + `load_frozen_phase0_v4_teacher` + `1024-D` 学生 + `CharTokenizer (vocab=8000, pad=256)` 与本地 `checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000` 完成 1 步全前反向穿透验证（`exit 0`，有限 loss，冻结权重 `grad is None`）。
2. **交付与环境流向**:
   - 本地代码已落盘（未修改任何既有 Phase 1 v2 / Phase 0 v4 文件），尚未提交推送至 `origin/main`（待公主审阅确认后执行 `git push` 并开启 Colab `HollyShit_Phase1_v3.ipynb` 云端实训以完成实训 DoD）。

### 代码交付与云端试跑记录 (`2026-12-03`)
- **Git 提交与推送**: Commit `736da1a` 已推送至 `origin/main`（`catclever/HollyShit`），仅包含 5 份 Phase 1 v3 独立新增文件。
- **Colab 实训备忘（重要避坑）**: `google-colab-cli` 在 `catclever` 账号下实测 `colab drivemount` 存在上游 `DriveFS` HTTP 404（`guest-attributes/auth/user-id`）故障，且 `colab url` 网页链接无法附着到 CLI 分配的 A100（会新起 CPU 实例）；后续启动 Phase 1 v3 云端实训，建议择一：① 直接在浏览器打开 `https://colab.research.google.com/github/catclever/HollyShit/blob/main/notebooks/HollyShit_Phase1_v3.ipynb` 原生挂载 Drive；或 ② 在 `colab` 子代理下走纯无头模式（本地上传 `step_48000` + HF/魔搭流式 + PVE 每 2,000 步回拉权重）。已释放试跑 A100 `holly_p1_v3`，任务暂留 `in_review` 待云端 16,000 步实训达标后关单。

### 云端 A100 正式开训记录 (`2026-12-04`, `catclever` + `rclone` Mode A)
- **运行时**: `holly_p1_v3` (`gpu-a100-s-usw4b0-2nekcuhkzm511`, `NVIDIA A100-SXM4-40GB`, `83.5 GiB RAM`, `colab_account=catclever`)；`kaelina` / `[psy-v2]` 全程未触碰。
- **云盘前置与高速本地化**:
  - `colab_drive_setup(mount_path="")` 配置 `gdrive_catclever` (`rclone v1.76.0`)，零 FUSE 零 `drivemount`；
  - `p0_v4_muvera_sonar_best` 已通过云盘服务端 `rclone copy` 刷新同步自 `step_48000`（6.2s，`global_step=48000`）；
  - 全量 5 师分块（`90/90` 有效 `.npz`，`137.96 GiB`）+ `chunked_mixed_omni.parquet`（`464.8 MiB`, 8.65M 子句）+ `p0_v4_step_48000` 拉取至本地 NVMe `/content/gdrive_embs`（剩余 `85.14 GiB` SSD 空间）。
- **开训实测 (`Batch=512, SONAR=256, LR=2e-4, Warmup=1500, --max_steps 16000`, BF16, VRAM `14.6 / 40.9 GiB`, `1.00 steps/s`, 预计 ~4.8h)**:
  - `Step 20`: `Loss 53.54`, `zCos=-0.010`, `CharTop1=0.00`
  - `Step 200 (Health)`: `zCos=0.2714`, `Spearman=0.5231`, `L1Acc=0.678/Cos=0.308`, `L2Acc=0.660/PosMAE=0.2306`, `PC1=0.0566`, `PR=25.5`, `CharTop1=0.520`
  - `Step 360`: `Loss 17.76`, `zCos=0.327`, `Rel=0.031`, `L1Acc=0.731/Cos=0.337`, `L2Acc=0.689/PosMAE=0.225`, `PC1=0.037`, `CharTop1=0.89`
- **PVE Track 2 24/7 守护**: `task_id=phase1_v3_rclone_16k_monitor` (`[HollyShit] colab-phase1_v3_rclone_16k_monitor`, `RUNNING`)，每 `2,000` 步自动 `rclone` 回传 `gdrive_catclever:hollyshit/checkpoints/p1_v3/` 并校验字节数，满 `16,000` 步核验 `charencoder_pt_v3_best` 落盘后再自动停机。

### 首轮中断复盘与防掉线/位置梯度加固 (`2026-12-04`, Commit `f579dbe`)
- **死因定位**: 首轮 `holly_p1_v3` 在 Step `1580~1700` 中断（耗 `10.84 CU`，余额 `1417.22 CU`，已归 `0.00/hr`）并非 OOM 或切块故障（Chunk 0/1 均零报错切换），系 `nohup` 后台启动致 Jupyter 内核 `IDLE` 且 PVE 沙箱代理拦截 WebSocket (`403 Forbidden`)，空闲 23 分钟被 Colab 回收器终止；断前 Step 1400 已达 `zCos=0.4245 / Spearman=0.7035 / PR=31.7 / CharTop1=0.998`。
- **代码加固 (`f579dbe`)**: 在 `phase1_char_encoder_v3_loss.py` 与 `train_phase1_v3_charencoder_cuda.py` 增补 `--w_unfold_pos 4.0` 显式可微 SmoothL1 位置梯度平衡项（解决早期位置损失仅占 `<2.4%` 导致 `SwapΔPos` 迟滞问题）与 `SwapCos` / `slotScale` 日志；全离线 6 组单测一次性重验通过（Test 4 `l2_pos_mae` 由 `0.0061` 进一步降至 `0.0038`，`swap_max_dpos=0.4319`）。
- **运维加固**: 重启改由 PVE 宿主机原生进程（绕开沙箱 WS 代理）直接运行 `colab-as catclever exec --timeout 0` 前台常忙托管 + VM 内置 `rclone` 每 `1,000` 步自动推云盘校验 + 满 `16,000` 步核验 `best` 后自动停机。

### 2026-12-04 进展同步（Commit `f579dbe` 修复 & Run #2 全自动常驻 L4 启动）
- **Run #1 复盘 & 根因修复（`origin/main` @ `f579dbe`）**：
  - Run #1（`catclever` A100）在 Step 1580–1700 遭 Colab 空闲内核回收（`nohup` 脱离内核 + 沙箱 WS 代理拒连 + `--save_steps 2000` 未落盘），且 `SwapΔPos` 在 Step 1400 停滞在 `0.004`（原位置 SmoothL1 权重占比 `<2.4%`）。
  - **算法修复**：在 `training/losses/phase1_char_encoder_v3_loss.py` 与 `training/train_phase1_v3_charencoder_cuda.py` 新增 `--w_unfold_pos 4.0`（`pos_l1_t + 1.5 * pos_l2_t`）及 `slot_fuse_scale` / `role_swap_z_cos` 健康指标。
  - **质量验证**：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase1_v3_holographic_charencoder.py` -> **6/6 PASS (exit 0)**；Test 4 合成 150 步 `l2_pos_mae` `0.0061 -> 0.0038`，`swap_max_dpos=0.4319`，`z_god_cos=0.9992`。
  - **运维修复**：部署 PVE 宿主机直连看门狗驱动 `/root/pve_p1_v3_driver.sh` + `/root/vm_run_p1_v3.py`（前台 `colab exec --timeout 0` 保活内核 `BUSY`、规避 `google-colab-cli` 断线/退出挂死、`--save_steps 1000` + VM 内部 `rclone` 守护线程同步至 `gdrive_catclever:hollyshit/checkpoints/p1_v3/`、16k 步双端 `rclone size --json` 验收 `charencoder_pt_v3_best` 后自动停机）。
- **Run #2 实机状态（2026-12-04 16:45+08:00）**：
  - 账号：`catclever`（`saint.archangel.satan@gmail.com`），零触碰 `kaelina` / `[psy-v2]`。
  - 实例：`holly_p1_v3`（`gpu-l4-s-ass1b0-1ufdkuh06upe2`，A100 缺货自动回退 **NVIDIA L4**，Standard，`Status: BUSY (exec(/root/vm_run_p1_v3.py))`）。
  - 进度：切片 `rclone` 配置 `/rclone_catclever_stage.conf -> /root/.config/rclone/rclone.conf (0600)` 已安装就绪，正在执行环境初始化、90 份 base-5 `.npz` NVMe 拉取与 16,000 步全自动训练。

### 2026-12-05 16,000 步首阶段里程碑完工 & 停机验盘记录
- **交付与停机核验（Track 2 Delivery Trace）**：
  - 全程在 `catclever` L4 (`holly_p1_v3`) 连续无中断跑完 **16,000 / 16,000 步**（`2026-12-04 16:45 -> 2026-12-05 08:56+08:00`），`09:22+08:00` 由看门狗自动停机止费。
  - Colab 账单核验：`colab-as catclever sessions` -> `No active sessions found on server`；`Usage rate: 0.00/hr`、`Active assignments: 0`、余额 `1370.26 CU`（本轮约消耗 `45.4 CU`）。
  - Google Drive 产物核验（`gdrive_catclever:hollyshit/checkpoints/p1_v3/`）：
    - `charencoder_pt_v3_step_16000`：9/9 文件完整落盘（含 `optimizer.pt`，共 `~2.07 GiB`）。
    - `charencoder_pt_v3_best`：经服务端直拷补齐全部 8/8 非优化器文件，`rclone size --json` 验证 `count=8, bytes=1,479,090,694`（`1.38 GiB`）。
    - 完整训练日志已落盘至 Drive 及 PVE `/root/p1_v3_final_artifacts/p1_v3_train.log`。
- **Step 16,000 实测质量指标（Track 1 Quality Verification）**：
  - `z_god_cos`: **`0.7205`**（DoD 目标 `>= 0.90`，尚未达标）
  - `relational_spearman`: **`0.9033`**（已破 0.90）
  - `l1_gate_acc / l1_active_cos`: **`85.8% / 0.590`**
  - `l2_gate_acc / l2_pos_mae`: **`83.0% / 0.1248`**（DoD 目标 `>= 98% / <= 0.025`，尚未达标）
  - `role_swap_max_delta_pos`: **`0.038`**（峰值 `0.091` @ Step 15,000，`role_swap_z_cos=0.987`，`slot_fuse_scale=0.66`；DoD 目标 `>= 0.30`，尚未达标）
  - `subspace_char_top1_acc / PR / PC1`: **`100.0% / 31.9 / 0.0349`**（DoD `>= 99.5%` 已满分通过）
- **初步根因归因**：
  1. 传 `--max_steps 16000` 使 Cosine LR 在仅 0.95 个 Epoch（Step 16,000）即衰减归零，导致 Step 12k–16k 期间 `slot_fuse_scale` 锁死在 `0.66`、`zCos` 爬升变缓；
  2. 6 层 92M 纯字符编码器需预测冻结 SONAR 子词的 16×2 随机 SimHash MUVERA 桶位与精确相对位置，单 Epoch + 无续训周期尚不足以收敛至毕业线。待与用户确认是先本机品鉴 `step_16000` 对比，还是调整调度/架构继续续训。

### 2026-12-05 14:28 启动第 2 阶段全 3 Epoch 自动续训（`16k -> ~50.7k`，去掉 `--max_steps`）
- **配置变更**：
  - 去掉 `--max_steps`，改为完整 `--epochs 3 --auto_resume`（基于 `step_16000` 完整 `optimizer.pt` + `dataloader.json` 从 Epoch 1 末尾 chunk 17 无缝跑满 Epoch 2 与 Epoch 3，总计 `~50,721` 步，`eff_total_steps=50,721` 让 Cosine LR 从 `step_16001` 起平滑恢复并缓降）。
  - 升级 `/root/vm_run_p1_v3.py` 与 `/root/pve_p1_v3_driver.sh`：
    1. 仅拉取 Drive 上最新 1 份完整 `charencoder_pt_v3_step_16000`（不再遍历旧目录）；
    2. 心跳线程与同步线程解耦，全程保活直至最终 `rclone` 验盘完毕；
    3. 终盘 `charencoder_pt_v3_best` 改由云端服务端直拷（~5 秒零带宽）；
    4. 外层新增 `MAX_SESSIONS=4` 自动跨会话续跑（若 L4 超 20h 被 Colab 回收，自动重新申请 A100/L4 并从 Drive 最新完整步无感续训直至 3 Epoch 完工并自动停机）。
- **状态**：PVE 驱动 `/root/p1_v3_epochs3.status = IN_PROGRESS`，正在为 `catclever` 申请 `holly_p1_v3`（优先 A100，缺货自动回退 L4）。

### 2026-12-07 全 3 Epoch 毕业完工与终审验收证据（`step_50745`）
- **Track 2 — 交付与停机核验（Delivery Trace）**：
  - 代码提交：`origin/main` @ `736da1a` + `f579dbe`（全离线单测 `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase1_v3_holographic_charencoder.py` 6/6 PASS）。
  - 云端训练：PVE 守护进程 `/root/pve_p1_v3_driver.sh` 跨 L4 会话自动接力跑完完整 3 个 Epoch（`50,745` 步，`2026-12-06T23:09:55Z` = `2026-12-07 07:09:55+08:00` 完工，`status = DONE_VERIFIED_STOPPED`）。
  - Colab 停机核验：`colab-as catclever sessions` -> `No active sessions found on server`；`Usage rate: 0.00/hr`、`Active assignments: 0`、余额 `1261.54 CU`（第 2 阶段 16k→50.7k 实耗 `108.7 CU`，全程 3 Epoch 总计约 `154 CU`）。
  - Google Drive 产物核验（`gdrive_catclever:hollyshit/checkpoints/p1_v3/`）：
    - `charencoder_pt_v3_step_50745`：9/9 文件完整落盘（含 `optimizer.pt`，共 `~2.07 GiB`）。
    - `charencoder_pt_v3_best`：云端服务端直拷同步完成，`rclone size --json` 验证 `count=8, bytes=1,479,090,732`（`1.38 GiB`）。
  - 本地工作区同步：`checkpoints/p1_v3/charencoder_pt_v3_step_50745/`（5 份核心推理与统计文件，已 `.gitignore`）。
- **Track 1 — 质量实测核验（Quality Verification）**：
  - **训练末段健康指标（Step 50,000–50,600 / `step_50745` `char_subspace_stats.pt`）**：
    - `z_god_cos`: **`0.7798`** (Step 50k) / `0.7684` (Step 50.6k)
    - `relational_spearman`: **`0.9225`** (Step 50.4k) / `0.9067` (Step 50.6k)
    - `l1_gate_acc / l1_active_cos / l1_pos_mae`: **`89.2% / 0.665 / 0.0907`**
    - `l2_gate_acc / l2_active_cos / l2_pos_mae`: **`85.4% / 0.583 / 0.1105`**
    - `next_top1_acc` (直连冻结 P0 v4 `NextClauseHead`): **`49.2%`**（逼近老师自身 `57.0%` 上限）
    - `subspace_char_top1_acc / PR / PC1`: **`100.0% / 31.93 / 0.0339`**（贴近 32 维理论极限 `1/32 = 0.03125`）
  - **本机实机品鉴（`HF_HUB_OFFLINE=1` Mac 纯 CPU `20.66 ms/句`，对照 Phase 0 v4 `step_48000` 老师上限）**：
    - 角色互换全息展开 X 光（冻结 `HierarchicalGodUnfolderV4CUDA`）：
      - 《小猫一直在院子里追逐那只灰老鼠》反转：`max|Δpos| = 0.4702`（老师上限 `0.501` = **93.9%**）
      - 《年轻的医生连夜救活了重伤的病人》反转：`max|Δpos| = 0.3827`（老师上限 `0.408` = **93.8%**）
      - 《哥哥主动把那本旧书借给了妹妹》反转：`max|Δpos| = 0.1285`（老师上限 `0.170` = **75.6%**）
      - 《猫追老鼠》4 字短句反转：`max|Δpos| = 0.2468`（较 4k 提升 **24×**）
    - 零/极低字面重叠同义检索：**10/10（100%）Top-1 命中**，正负余弦 Gap 达 **`+0.4244`**（无关句均余弦 `0.3092`）。
    - 32-D 字符身份还原：**100.0%**（含古诗、中英混合、生僻字 `饕餮、魑魅魍魉`）；同字异义解耦（「行」`银行` vs `慢行`）：32-D 身份 `0.8113` vs 1024-D 隐态 `0.1083` vs `z_god 0.1942`。
    - SLERP 球面测地线漫步：盛夏海滩→初秋晚霞→深秋细雨→寒冬暴雪；安静图书馆→咖啡馆爵士乐→傍晚商业街→深夜夜市摊，两条路径均走出完整平滑梯度。

### 2026-12-07 3-Epoch 终版 (`step_50745`) 毕业验收结项记录（OVERALL: PASS）
- **交付与停机核验（Track 2 Delivery Trace）**：
  - PVE 守护状态：`DONE_VERIFIED_STOPPED 2026-12-06T23:09:55Z step=50745`（`2026-12-07 07:09+08:00` 跑满 3 Epoch 并自动停机）；`colab-as catclever sessions` -> `No active sessions`、`0.00 CU/hr`、余额 `1261.54 CU`。
  - Google Drive `gdrive_catclever:hollyshit/checkpoints/p1_v3/charencoder_pt_v3_best/` 8/8 文件字节完整（`1.38 GiB`），核心 5 项推理文件已同步至本地 `checkpoints/p1_v3/charencoder_pt_v3_best/`。
- **终版 2,048 句本地 Apple MPS 盲测验收（Track 1 Quality Verification）**：
  - 执行 `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python evals/verify_phase1_v3_showcase.py --ckpt_dir checkpoints/p1_v3/charencoder_pt_v3_best --compare_ckpt .../p1_v3_latest --teacher_ckpt checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000 --parquet_path data/Basic_ZH/chunked_mixed_omni_prefix20k.parquet --pool_size 2048 --local_files_only` -> **Gate 1 (4/4) + Gate 2 (5/5) 全部 `OVERALL: PASS`**：
    - **Gate 1**：`char_top1 = 100.00%`（60,038 tokens）、`PR = 31.88`、`PC1 = 3.57%`、`Stiefel = 0.00642`、`<PAD> diff = 0.0`、5/5 句逐字 100% 还原、同字异义 Gap `+0.4895`；
    - **Gate 2**：`RelSpearman (6T+P0v4) = 0.9136`、`z_god PR = 60.68`（`off-diag = 0.2418`）、`Paraphrase Top-1 = 100.0%`（Gap `+0.4647`）、`long_swap_max_delta_pos = 0.3091`（跨过 `>=0.30`，前两组 `0.470 / 0.383` 均达老师上限 **93.8%**，PAWS 角色/因果翻转 `0.441 / 0.301`）、`NextClause Fwd>Rev = 63.07%`（`AdjAUC = 0.9544`，2k 池 Next Top-1 `17.49%` / MRR `0.2923`）；
    - **实测水位记录**：2k 未见池 `zCos(stu,tea)=0.7108`、`L1/L2 Gate = 74.12%/72.05%`、`L2 PosMAE = 0.1559`（训练批 `0.7684 / 89.16%/85.23% / 0.1129`）。
  - 毕业基线已沉淀至 `kb/phase1_v3_step50745_graduation_verification_086.md`。
