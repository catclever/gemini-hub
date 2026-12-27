---
id: vocal_nuance_toggle_and_clear_scoop_cue_037
title: 默认显示骨干目标音、新增「唱腔细节」开关与醒目滑音弧线
status: completed
priority: medium
tags:
- frontend
- jianpu
- ux
session: conversation://6a059044-58e7-4e48-9f22-8d004930ef22
---

# 默认显示骨干目标音、新增「唱腔细节」开关与醒目滑音弧线

## 任务目标与背景
按公主反馈升级方案 B 默认读谱体验（frontend/src/components/ChordSheetView.tsx）：
1. 工具栏新增默认关闭的「唱腔细节」视图开关（showVocalNuance，仅当曲谱存在带 style_tag 的人声简谱音符时显示）。
2. 默认视图（showVocalNuance=false）：scoop/passing 音符（如 #4→5、#2→3）直接以目标骨干音 target_degree（5、3）显示为主音（保留 7↔1 跨八度修正），左侧配加粗琥珀色边条与清晰 SVG 上滑/下滑弧线/经过箭头，悬浮提示保留原唱半音说明。
3. 细节视图（showVocalNuance=true）：还原原唱半音（#4/#2）配更醒目的虚线边框与右侧 ↗5 / ↘3 / →5 角标；flat_onset/sharp_onset 额外显示紧凑音分偏差（如 -78¢）。
4. 滑音图标升级：用 11×11 SVG 弧线箭头替代原淡色角落字符，显著提升读谱辨识度。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - `mutagen sync flush rameau && ssh Antigravity '... npx tsc --noEmit && npm run build'`：`tsc --noEmit` 0 errors，`vite build` 打包 `1643` modules（`index-CqeI0YK1.js` 421.39 kB）成功（1.67s，exit code 0）。
- **交付与环境流向**：
  - 仅修改 `frontend/src/components/ChordSheetView.tsx`，已同步至 PVE `/root/Projects/Rameau`（暂未提交、未推送及未重建 CT 107，待公主确认）。

## 远端推送与生产部署（CT 107）
- **GitHub `origin/main`**：提交并推送 `aff5468`（`2056d65..aff5468`）。
- **CT 107 Docker Compose（`/opt/stacks/rameau`）**：已 Fast-forward 拉取 `aff5468` 并完成镜像重建（`rameau:local`），`rameau-api`（`Healthy`）与 `rameau-worker`（`Started`）均已上线运行。
