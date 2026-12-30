---
id: native_hig_light_app_icon_redesign_024
title: 重绘 Glint 原生 Apple HIG 浅色磨砂图标（与 Qled 视觉家族统一）
status: completed
priority: medium
tags:
- visual
- icon
- design
- polish
session: conversation://c75f1e0a-002d-45de-99a5-1c165babf1e2
---

# 重绘 Glint 原生 Apple HIG 浅色磨砂图标（与 Qled 视觉家族统一）

## 任务目标与背景
源自姐妹项目 Qled 的视觉复盘（会话 conversation://ee37aedc-6290-47de-a072-735c5d7564a6）：当前黑底 + 切面水晶发光图标在 macOS Dock 上与苹果原生图标（明亮自然棚拍漫射光、温润磨砂/亚克力/纸张材质、标准超椭圆无双层框）存在明显违和感。

任务目标：
1. 将 Glint 图标升级为与 Qled 同系的 Apple HIG 原生明亮语言（如：浅白磨砂珍珠底 `#F9FAFB -> #E6EBF1` + 温润平滑的电弧青 `#2DD4BF` / 暖金点缀磨砂亚克力四角星或光学徽章；避免死黑底、碎切面水晶宝石感、外溢霓虹光晕与双层内框）。
2. 重新导出 `Resources/AppIcon.icns` 与 `Resources/AppIcon.png`，确保标准 macOS Superellipse 裁切与透明通道干净。
3. 同步检查 README.md / README.zh-CN.md 底部姊妹项目是否已互链 `https://github.com/catclever/qled`（若未加则顺手补齐双向互链）。
4. 重编安装 `/Applications/Glint.app` 并视需要更新 GitHub Release 资源。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 已产出的 Scheme B AI 液态玻璃候选稿
- **原图路径**：`/Users/kael/.gemini/antigravity/brain/ee37aedc-6290-47de-a072-735c5d7564a6/glint_app_icon_scheme_b_1798617100978.jpg`（`344 KB` JPEG，纯白底居中珍珠白磨砂陶瓷超椭圆 + 电弧青液态果冻玻璃四角星 + 磨砂白内棱 + 右上角迷你琥珀金小星 + 青色焦散投影）
- **后续动作**：确认采用后，裁切外圈白边至标准 macOS HIG 透明超椭圆 `824×824`（于 `1024×1024` 画布内），生成全尺寸 `Resources/AppIcon.icns` 与 `256×256` `Resources/AppIcon.png`，重编安装 `/Applications/Glint.app` 并核对 README 姊妹互链 `https://github.com/catclever/qled`。

- **已同步至 Glint 元数据目录（持久归档）**：`/Users/kael/.gemini/Projects/glint/design/glint_icon_scheme_b_ref.jpg`（`344 KB`），可直接取用。

## 验证结论

### 1. 质量验证（Quality Verification）
- **超椭圆裁切与透明通道验证**：基于 `/Users/kael/.gemini/Projects/glint/design/glint_icon_scheme_b_ref.jpg`（`1024×1024`），精确测量珍珠白陶瓷超椭圆边界（`201..823`，边宽 `622px`），裁剪 `cropRect = (202, 202, 620, 620)` 并以 `n=5` 标准 macOS HIG 连续超椭圆蒙版缩放至 `824×824`（居中于 `1024×1024` 透明画布，附微柔投影与 `1.5px` 内高光描边）；通过浅色/深色背景双拼预览图肉眼核验四角无白边/暗边残留。
- **全尺寸图标生成与元数据校验**：
  - `Resources/AppIcon.icns`（`1.5M`，`1024×1024`，`hasAlpha: yes`，内含 `icp4`/`ic11`/`icp5`/`ic12`/`ic07`/`ic13`/`ic08`/`ic14`/`ic09`/`ic10` 全部 10 组槽位）。
  - `Resources/AppIcon.png`（`72K`，`256×256`，`hasAlpha: yes`）。
- **本地应用图标与签名验证**：因并发会话正在推进 `#025`（`download_progress_indicator_mode_a_and_b_025`），`build_app.sh` 触发编译时短暂命中对方合入中的 `DownloadPolicy_task_025.swift`；为避免夹带未验收并发代码，已将新 `AppIcon.icns` 精准热替换至 `/Applications/Glint.app/Contents/Resources/AppIcon.icns`，沿用 `Glint Local Dev Signing` 重签（`codesign --verify --deep --strict` 通过，保留辅助功能 TCC），并完成 `touch` + `lsregister -f` 刷新。

### 2. 交付追踪（Delivery Trace）
- **Commit SHA**: `d8da432` (`style: redesign Glint app icon to Apple HIG liquid glass and link Qled companion repo`)
- **远端推送**: `origin/main`（`997bdb1..d8da432`，仅提交 `#024` 的 4 个文件：`Resources/AppIcon.icns`、`Resources/AppIcon.png`、`README.md`、`README.zh-CN.md`，未碰 `#025` 并发改动）
- **README 互链**: `README.md` 与 `README.zh-CN.md` 均已补齐姊妹项目 `https://github.com/catclever/qled` 双向互链。
- **待跟进说明**: GitHub Release `v0.1.0` 的 DMG/ZIP 安装包暂未覆盖重打包（避免混入 `#025` 未提交改动）；待 `#025` 验收提交后可一并发布新版 Release（或按需重打 `v0.1.0`）。
