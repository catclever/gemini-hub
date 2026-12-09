---
title: Chromium Fixed 背景图层在 Split-Pane 宽度过渡动画下的栅格瓦片冻结裁切陷阱与双重根治规范
description: '记录辅助分栏（aux-pane-split）在展开过渡动画（transition: width 500ms）下导致 background-attachment:
  fixed 发生栅格瓦片冻结、右侧呈现硬切黑边断层的底层物理机理，以及 transition-duration: 0s 与主动 resize 触发器的双重根治方案。'
date: '2026-11-12'
---

# Chromium Fixed 背景图层在 Split-Pane 宽度过渡动画下的栅格瓦片冻结裁切陷阱与双重根治规范

## 1. 现象描述 (Symptom)
在 Antigravity 侧边栏新建/总览面板（`[data-testid="side-panel-new-tab-view"]`）中应用编辑器同款高透黑曜石毛玻璃样式（`linear-gradient(...)` + `var(--antigravity-bg)` + `background-attachment: fixed`）后：
- **故障现象**：刚点击唤出侧边栏或新建面板时，面板左侧约 478px 正常呈现通透毛玻璃壁纸，但右侧约 200px+ 区域突兀地变为纯黑底色，形成一条清晰的垂直硬切断层；
- **自愈特性**：如果在此状态下手动触发一次页面刷新（`Cmd+R` / `F5` / CDP reload），面板背景立刻自愈，全宽范围内均呈现完美的毛玻璃壁纸，黑边彻底消失。

---

## 2. 底层机理与根因分析 (Root Cause Analysis)

该问题是 Chromium (Blink/Skia) 渲染引擎与现代弹性分栏库（Split-Pane）在动态几何形变时的经典合成器陷阱：

### 1) 栅格瓦片冻结 (Raster Tile Freezing on Fixed Backgrounds)
- 当侧边栏从收拢（`width: 0px`）展开至最终目标宽度（约 `694px`）时，Antigravity 内置分栏组件对分栏根容器（`[data-testid="aux-pane-split"] > div`）应用了内联动画规则：
  `transition: width 500ms var(--ease-expo-out), height 500ms var(--ease-expo-out)`，且外层带有 `overflow: hidden`；
- 在 Chromium 的分层合成架构（Layer Compositing）中，`background-attachment: fixed` 属于视口投影图层。当它位于带有 `overflow: hidden` 且正处于 `transition: width` 补间动画的 DOM 容器内时，Chromium 的 Skia 栅格化流水线仅在动画首帧按照容器当前的最小布局边界（`min-width: 308px` + 内部内边距，采样点实测为 `x ≈ 478px`）为其分配并光栅化背景瓦片（Raster Tile）；
- 在随后的 500ms 补间插值期间，Compositor 线程只负责对已分配的图层进行几何变形，**绝不会主动实时扩充并重绘该 fixed 瓦片的物理纹理内存**；
- 结果：容器最终虽然被拉伸到了 `694px`，但其内部承载视口背景的纹理瓦片依然停留在最初的 `478px` 宽度。`478px` 以右的超界区域因缺少视口壁纸纹理，只能裸露出底层默认的 Canvas 底色或深色渐变（`rgb(7, 7, 8)`），形成了视觉上的黑边断层。

### 2) 为什么页面刷新（Page Reload）可以“自愈”？
- 当页面重新加载时，由于 SPA 状态已持久化，分栏组件在第 0 帧就直接以最终的静态物理宽度（`694px`）完成初次挂载，中途没有发生任何 `0px -> 694px` 的过渡补间动画；
- Chromium 在首帧即可感知完整的 `694px` 边界，因此一次性分配了覆盖全宽的瓦片内存，表现为完全正常。

---

## 3. 现在的双重根治方案 (The Dual-Track Solution)

针对上述物理特性，采用“消除动态中间态”与“主动触发图层重绘”双重机制：

### 方案 A：消除过渡补间延迟（CSS 根治）
直接抹除分栏容器的过渡动画，使分栏就绪时直接瞬达目标物理尺寸，彻底消除由 500ms 补间过程引发的初始瓦片冻结：
```css
/* 彻底消除辅助分栏展开动画延迟 (transition: 0s) 避免 Chromium fixed 图层在动态展开阶段发生裁切黑边 */
#root [data-testid="aux-pane-split"] > div {
    transition: none !important;
    transition-duration: 0s !important;
}
```

### 方案 B：面板挂载主动触发视口重绘 (JS 渲染泵)
在 JavaScript 运行时中通过 `MutationObserver` 监听 `side-panel-new-tab-view` 的 DOM 挂载事件。一旦侦测到新建面板进入可视区，立即触发 `window.resize` 与 `requestAnimationFrame`，强制驱动 Chromium 的渲染引擎对当前视口的所有 fixed 投影图层执行一次同步重绘：
```javascript
// 监听新建标签页/总览视图挂载，触发视口重新计算保证 fixed 背景图层瞬间满宽渲染
const newTabObserver = new MutationObserver((mutations) => {
    for (const m of mutations) {
        for (const n of m.addedNodes) {
            if (n.nodeType === 1 && (n.matches?.('[data-testid="side-panel-new-tab-view"]') || n.querySelector?.('[data-testid="side-panel-new-tab-view"]'))) {
                window.dispatchEvent(new Event('resize'));
                requestAnimationFrame(() => window.dispatchEvent(new Event('resize')));
            }
        }
    }
});
newTabObserver.observe(document.body || document.documentElement, {
    childList: true,
    subtree: true
});
```

### 方案 C：黑曜石高透毛玻璃样式定义
```css
#root [data-testid="side-panel-new-tab-view"] {
    background-image:
        linear-gradient(rgba(11, 14, 20, 0.60), rgba(11, 14, 20, 0.68)),
        var(--antigravity-bg, none) !important;
    background-size: cover !important;
    background-position: center !important;
    background-repeat: no-repeat !important;
    background-attachment: fixed !important;
    background-color: transparent !important;
    backdrop-filter: blur(24px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(24px) saturate(140%) !important;
}
```

---

## 4. 架构禁忌与铁律 (Rules of Thumb)
1. **禁止在具有 `transition: width/height` 的容器内直接依赖未解耦的 `background-attachment: fixed`**：凡涉及动态拉伸/滑动的侧边栏或抽屉面板，若必须使用 `fixed` 壁纸投影，必须要么将容器的补间过渡时间设为 `0s`，要么配合使用 `window.resize` 强制重绘，否则必然产生光栅化裁切断层；
2. **区分“静态全屏挂载”与“动态动画展开”**：静态测试（如直接按刷新）正常的 fixed 效果，绝不代表动态打开时正常，必须通过运行时探针和动态展开操作进行双重边界验证。
