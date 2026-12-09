---
id: video36_qa_gate_and_batch_triage_074
title: 36F 质量门禁 1-3 + Studio 红黄绿灯分流与一键修复 + 首批 25-30 株实战
status: completed
priority: high
tags:
- qa-gate
- video36
- studio
- batch-production
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

## 任务目标（标准版 QA 门禁 + Studio 轻量分流修复 + 首批 25–30 株实战）
为大批量生产剩余 363 株 36F 植物落地全自动质量门禁 1 + 2 + 3，并在现有 Botanist Studio 中增量接入红黄绿灯筛选、原地一键修复（翻转方向 / 切换抠图模式重切）与批量发布按钮，随后启动第一批 25–30 株 V2 ep20 实战推理与门禁验证。

## 实施范围
1. **核心 QA 门禁模块 (`tools/video36_qa_gate.py`)**：
   - **Gate 1（推理前输入预检）**：校验 `ref_000_sq.png` 纯白四角 (`>= 252`)、前景高度占比 (`55%–88%`)、四边安全留白 (`>= 4%`)、无 `3d_npr_render` 冲突词，并输出浅色花瓣高风险标记 (`light_blossom_ratio`)。
   - **Gate 2（原始 49F 视频体检）**：校验 `49F, 512×512`、四角纯白无色偏 (`>= 245`, `max-min <= 12`)、`cut_spike_ratio <= 1.8`、首尾闭环 `F00 vs F48 IoU >= 0.78`、全周高度/面积变异系数 `CV <= 0.14`、防纸片最小宽/最大宽比、防 180° 乒乓反转/停转检测；光流方向采用前景下层主光流，仅对明确逆时针或歧义样本精准标黄 `WARN`（杜绝 `plant_0000` 背叶干扰误翻）。
   - **Gate 3（切图抠图与根部锁稳门禁）**：
     - 根部漂移阈值校验：`rx_med_err_px <= 6.5`, `ry_med_err_px <= 6.0`, `max_below_root_px <= 35.0`, `rx_amp_px <= 14.0`。
     - **自动白花防抠穿**：对比 `pockets` vs `strict_pockets` 的内部前景像素损失率，若损失 `> 3.5%` 自动切换 `--key-mode strict_pockets` 重切并记录原因。
     - 将结构化 `qa_gate: {status: "PASS"|"WARN"|"FAIL", reasons: [...], metrics: {...}, checked_at}` 写入每株 `metadata.json`，并支持对现有全部 20 株执行批量离线回填体检。
2. **管线集成 (`tools/plant_video36_pipeline.py` & `tools/turntable_model_lab/phase3_v2_batch_infer.py`)**：
   - `plant_video36_pipeline.py` 新增 `--auto-key-mode`（白花穿孔自动切 `strict_pockets`）与每次 `atlas` 切片自动运行 Gate 3 写入 `metadata.json -> qa_gate`。
   - `phase3_v2_batch_infer.py` 支持动态批量 `--plant-ids-file` / `--batch-name` 打包（为 25–30 株滚动放量做好准备，自动运行 Gate 1 预检，自动从 `manifest.json` 合成干净 V2 Prompt，严禁出现 `3d_npr_render`）。
3. **Botanist Studio 增量升级 (`tools/botanist_studio.py`)**：
   - 保持 100% 向后兼容 `Tests/test_botanist_studio_video36_048.py` 及所有受保护文件不变。
   - 在 360° 转盘筛选下新增 **QA 红黄绿灯筛选徽章（🟢 PASS / 🟡 WARN / 🔴 FAIL / 草稿）**、**一键批量发布 🟢 达标草稿**（`POST /api/video36/publish_batch`），以及工坊弹窗内新增 **一键原地修复按钮**：
     - `⇄ 翻转顺逆时针重切`（`POST /api/video36/reslice` 透传 `reverse_spin`, `key_mode`, `sampling="linear"`, `draft` 保留原发布状态）。
     - `✂️ 切换抠图模式重切`（`pockets` / `strict_pockets` / `border_only`）+ 画布暗橄榄底 `#6D674E` 切换按钮。
4. **首批 25–30 株实战验证**：
   - 先对现有 20 株跑完 QA Gate 体检验证阈值零误杀、精准标出历史案例；
   - 筛选第一批 25–30 株尚未做 36F 的启用植物，过 Gate 1 -> `kaelina` Colab V2 `ep20` 推理（带自动 Token 刷新 + 每株落盘校验 + Gate 2 硬失败换 seed 原地重抽 1 次）-> 自动切 `440px` 草稿 + Gate 3 门禁入库 PVE Studio 供验收。

## 验证结论

### 1. 质量验证（代码单测 + 门禁实测校准 + 首批 25 株全链路实战）
- **单测回归（合入后单次验证）**：
  - `uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python -m unittest Tests/test_video36_qa_gate_074.py Tests/test_botanist_studio_qa_074.py Tests/test_phase3_v2_batch_infer.py Tests/test_phase2_v2_lab.py -v` -> **33/33 OK**（含门禁 1/2/3、白花穿孔检测、`build_species_specs_from_manifest`、Studio `/api/video36/qa_audit`、`/api/video36/reslice`、`/api/video36/publish_batch` 与 UI 标记校验）。
  - `Tests/test_botanist_studio_video36_048.py`（真实本地 HTTP 端口集成回归）-> **1/1 OK (`0.938s`)**；合入前前端 `<script>` `node --check` 语法校验 `rc=0`。
- **真实数据门禁校准**：
  - 结合实测 20 株校准了 `tools/video36_qa_gate.py` 的 4 项物理判据（逐帧自适应背景阈值、`petal_like + med_diff_chroma` 区分真白花穿孔与细叶白隙、`rx_amp_px == 0.0` 常值枢轴锁容差、`bottom_clearance_px` 真实底边裁切余量），校准后 `Tests/test_video36_qa_gate_074.py` **18/18 OK (`3.266s`)**，现有 20 株体检结果精准收敛为 **PASS 13 / WARN 6 / FAIL 1（唯一遗留 220px `plant_0177`）**。
- **首批 25 株 Category A 实战推理与切图验收（`kaelina` L4，`psy-b1`）**：
  - **门禁 1 预检**：25 株（含最后 1 株旧版 `220px` `plant_0177` 曼陀罗 + 24 株高优先级 Category A 物种）本地 `prep` 后预检 **21 PASS / 4 WARN / 0 FAIL**，5×5 拼图肉眼确认全部纯白底无花盆。
  - **Colab 纯 `bf16` 推理 + 门禁 2**：25/25 一次性全部通过 Gate 2 校验（`retried=False` 25/25）并在 PVE 与 Mac 端双重通过 SHA256 校验；总耗仅 **17.00 CU**（均价约 `0.68 CU/株`）；`colab sessions` 确认 `No active sessions found on server`，`colab usage` 确认 `Usage rate: 0.00/hr`, `Active assignments: 0`，余额 **`2338.93 CU`**。
  - **门禁 3 切图与暗橄榄底（`#6D674E`）全量视觉复检**：
    - 旧版 `220px` `plant_0177_video36` 已备份至 `tools/turntable_model_lab/legacy_220px_backup/plant_0177_video36`。
    - `--auto-key-mode` 精准自动为全部 5 株白花物种（`plant_0177` 曼陀罗、`plant_0075` 欧洲荚蒾、`plant_0081` 曇花屬、`plant_0127` 鈴蘭、`plant_0138` 油桐）启用 `strict_pockets`，暗橄榄底复检确认花瓣 100% 实心无穿孔；19 株非白花保持 `pockets` 零误触。
    - 门禁精准揪出 2 株真逆时针样本（`plant_0156` 菊三七、`plant_0170` 蒺藜），已用 `--reverse-first-half --key-mode pockets` 翻转重切并复检暗底联系表通过（`plant_0170` 匍匐叶隙白点同步清除，`status: PASS`）。
    - 首批 25 株最终达成 **24 🟢 PASS / 1 🟡 WARN（`plant_0069` 垂葉花燭，逐帧肉眼确认为真顺时针）/ 0 🔴 FAIL**。

### 2. 交付与同步追踪
- **PVE 服务与 Mutagen 同步核验**：`ssh Antigravity` 重启 `[psy_garden] env`（`./start_services.sh`）并实测 `http://127.0.0.1:18087/api/video36/list` 返回：`PVE_36F_TOTAL: 44`、`HD_440: 44/44`（全库零残余 `220px`）、`QA_COUNTS: {'PASS': 37, 'WARN': 7, 'FAIL': 0, 'UNCHECKED': 0}`、`PUBLISHED: 4`；Studio（`18087`）与 Web Preview（`18088`）均为 `HTTP 200`。
- 待用户在 PVE Botanist Studio（`http://172.16.51.19:18087`）体验红黄绿灯筛选、一键修复与批量发布并确认验收后关闭卡片。

### 补充验收修正（2026-12-07）
- 根据用户复检反馈，确认 `plant_0128`（水杉）原视频前景下层光流 `lower_band_net_dx = -119.47` 本身为标准顺时针，早先在双层光流门禁上线前误加 `--reverse-first-half` 导致反向；已取消反转重切恢复 `reverse_spin: false`（`generated_at: 1796612791`）并同步至 PVE Studio。
