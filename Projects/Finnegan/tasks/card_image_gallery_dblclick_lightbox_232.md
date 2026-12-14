---
id: card_image_gallery_dblclick_lightbox_232
title: 卡片聚焦态图片双击查看大图与防误触编辑
status: completed
priority: medium
tags:
- frontend
- ui
- gallery
session: conversation://8cf1b474-c534-4ef2-97f7-34383f7dd698
---

### 需求背景
在卡片聚焦态下，双击卡片内任何位置会冒泡至 `UICard.svelte` 的 `on:dblclick={handleDoubleClick}` 触发外部编辑器，而 `CardImageGallery.svelte` 缺少查看大图（Lightbox）交互与双击拦截，导致极扁长图等图片无法双击放大预览。

### 实现方案
- 在 `frontend/src/components/cards/CardImageGallery.svelte` 中为单图与多图模式的 `<img>` 绑定 `on:dblclick|stopPropagation={() => openLightbox(...)}`（并在外层 `.card-image-gallery` 拦截 `dblclick` 冒泡），双击图片时打开大图预览而不触发卡片外部编辑器；双击卡片其他区域仍正常编辑。
- 基于原生 `<dialog>` + `showModal()` 实现 Top-Layer Lightbox 弹窗（逃逸卡片 `transform`/`overflow` 限制），支持 `Esc` 关闭、点击遮罩关闭（含 `closedby="any"` 与 WebKit/Safari `pointerdown`+`pointerup` 坐标回退）、多图左右按钮及键盘方向键切换，并设置 `overscroll-behavior: contain` 防止背景滚动穿透。

### 验证结论
- `npx --prefix frontend svelte-check --tsconfig frontend/tsconfig.json --output machine | grep "CardImageGallery.svelte"`：0 条报错或警告。
- `npm --prefix frontend run build`：Vite 生产构建通过（136 modules transformed）。
