---
id: pm_board_nested_blur_and_hide_159
title: 拆除 PM 看板双层嵌套毛玻璃并在关闭后 display:none 释放合成层
status: completed
priority: high
tags:
- performance
- gpu
- battery
- frontend
session: conversation://d4d8265a-22cb-43e5-b22a-f62d8a9b6cf3
---

## 背景与根因
CDP 实时 GPU 图层探测发现 `#leviosa-pm-board` 存在严重的双层嵌套 `backdrop-filter` 合成开销：
- 外层 3 列看板容器（每列 `389×2891 = 112 万 px²`）挂有 `backdrop-filter: blur(24px) saturate(1.6)` / `blur(4px)`；
- 列内任务卡片（`panel_inject.js:1685-1704`）又二次嵌套了 `backdrop-filter: blur(20px) saturate(1.8)` / `blur(8px)` / `blur(6px)`，叠加页面 174 个 `backdrop-filter` 节点；
- `#leviosa-pm-panel` 关闭时仅使用 `height: 0; transform: translateY(-100%)` 隐藏，未设 `display: none`，可能保留 GPU 合成层开销。

## 改造范围（仅修改执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js`）
1. 保留外层 3 个列容器的磨砂 `backdrop-filter` 质感不变（`panel_inject.js:1854-1874`）。
2. 移除内层任务卡片（`panel_inject.js:1685-1704`）上重复的 `backdrop-filter` / `-webkit-backdrop-filter`，改用质感接近的纯半透明玻璃底色 + 高光边框/微阴影，消除双层嵌套模糊。
3. 关闭 PM 面板时：在收起过渡动画（`0.3s`）结束后（监听 `transitionend` + `320ms` 兜底定时器，且在中途重新打开时及时取消），将 `#leviosa-pm-panel` 设为 `display: none`（及 `wrapper.style.visibility = 'hidden'`），彻底释放 GPU 合成层；初始化时也默认处于 `display: none` / `visibility: hidden`。
4. 重新打开 PM 面板时：立即恢复 `panel.style.display = 'flex'` 与 `wrapper.style.visibility = 'visible'`，确保展开动画丝滑。
5. 严格保留 12 月 18 日 `ResizeObserver`、幂等样式写入、项目切换栏 `#leviosa-pm-switcher-bar` 及所有既有功能。

## 验收标准
- 内层看板任务卡片 0 个 `backdrop-filter`，外层 3 列保留磨砂；
- 面板初始化及关闭动画结束后 `panel.style.display === 'none'` 且 `wrapper.style.visibility === 'hidden'`，快速反复开关无竞态闪烁；
- `node --check` 与 Node 单元测试全部通过。

## 验证结论
### 1. 质量验证（单测 + 线上 CDP 实测）
- **语法与单元测试（复用 Dev 沙箱证据）**：
  - `node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject_task_159.js`：通过（exit 0）。
  - `node /Users/kael/.gemini/antigravity/brain/b42c00c6-42e0-411f-9167-a554c2335d29/scratch/test_panel_inject_task_159.mjs`：**8 passed, 0 failed**。
- **热重载后线上 CDP 实测**：
  - `Uncaught exceptions`：**0**。
  - 初始化态：`#leviosa-pm-panel` `display: "none"`、`#leviosa-pm-wrapper` `visibility: "hidden"`。
  - 打开态（65 张任务卡片）：`display: "flex"`、`visibility: "visible"`；外层 3 列完整保留磨砂（`blur(24px) saturate(1.6)` / `blur(4px)` / `blur(24px) saturate(1.6)`），内层 **65 张卡片 `cardsWithBlur: 0`**。
  - 页面 `backdrop-filter` 总数：`174` → **`19`（打开）/ `15`（关闭）**；可见活跃合成层：`48` → **`11`（打开）/ `7`（关闭）**。
  - 关闭 500ms 后：`display: "none"`、`visibility: "hidden"`。

### 2. 交付追踪
- 已由 `merger` 备份至 `web/panel_inject.bak.js` 并合并至 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js`，已热重载生效。
- 待用户验收后标记 `completed` 并视需要同步 Git 仓库。

### 3. 最终交付与推送记录
- **用户验收**：已确认通过。
- **Git 同步与推送**：已将 `web/panel_inject.js` 同步至 `/Users/kael/Projects/antigravity-leviosa`，随 `#160`、`#161` 一并提交 `339025c` 并推送至 `origin/main`（`48206d5..339025c`）。
