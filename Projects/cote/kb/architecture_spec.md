---
title: 'Cote 核心架构与设计规范 (Dove Indigo #818CF8)'
description: 'Cote 多平台发帖与表单半自动投递工作台核心架构、姊妹项目生态边界、鸽羽靛 #818CF8 Design Tokens、外置站点适配器与
  Human-in-the-Loop 安全边界。'
date: '2027-01-01'
domain: architecture
---

# Cote 核心架构与设计规范

## 1. 产品定位与生态分工
- **Cote（信鸽舍 / 放飞台，`cote://`）**：基于 macOS 14.0+ 原生 `Swift 6 + AppKit + WKWebView` 构建的多平台发帖与表单半自动投递工作台（Bundle ID: `dev.local.cote`）。
- 与姊妹项目保持严格职责边界：
  - **Glint**（`#2DD4BF` Ion Cyan）：瞬态网页预览（Quick Look for URLs）与常驻工具抽屉。
  - **Qled**（`#F59E0B` Pulse Amber）：本地 `.md` / `.json` 可编辑 Quick Look。
  - **Curio**（`#E07A5F` Terracotta）：电商采选与 SKU 注入工作台。
  - **Cote**（`#818CF8` Dove Indigo）：多平台稿件改写包与真实登录态半自动填表放飞台。

## 2. 视觉 Design Tokens
| 语义角色 | 名称 | 色值 / 材质 | 适用场景 |
| :--- | :--- | :--- | :--- |
| Primary Accent | Dove Indigo（鸽羽靛） | `#818CF8` | IDE Peacock 主题色、当前激活平台指示条、选中稿件与主边框微光 |
| Ready / Filled | Signal Mint（信号薄荷） | `#34D399` | 字段全部注入完成（如 `3/3`）、可人工放飞提示 |
| Auth / Attention | Warm Amber（暖琥珀） | `#FBBF24` | 登录失效、人机验证介入、选择器未命中告警 |
| Window Surface | Night Loft Glass（夜鸽雾底） | `#111827` @ 82% + `.hudWindow` | 侧栏队列、底部 `34px` HUD 状态条底板 |

## 3. 核心架构与复用原则
- **零 Electron / 零无头爬虫**：直接复用真实登录态 `WKWebView` + `WKWebsiteDataStore(forIdentifier:)`（多账号物理隔离）。
- **外置站点适配器（`~/.config/cote/adapters/*.json`）**：域名 -> 发布页 URL -> 字段选择器/编辑策略与 `input`/`change` 事件派发规则均外置 JSON 配置，网站改版无需重编二进制。
- **底部 `34px` HUD 状态条（复用 Curio 范式）**：置于网页视口底部，规避 macOS `.titled + .fullSizeContentView` 顶部 `32pt` 标题栏事件拦截坑；显示当前平台、注入进度 `x/y`、重试注入、上/下一平台与手动标记已放飞。
- **冷启动防坑（复用 Glint 经验）**：`NSApplicationDelegate` 必须保持强引用；CLI/`cote://` 冷启动依赖已注册的 `lsregister` 应用包。

## 4. 安全与交互硬边界（Human-in-the-Loop）
- **硬停在待发布预览态**：自动填充标题、正文、节点/标签后立即停止，严禁自动点击最终 Publish / Submit。
- **零风控绕过**：遇到登录过期、CAPTCHA 或平台二次验证时高亮暖琥珀状态并原地交给用户手动处理。
