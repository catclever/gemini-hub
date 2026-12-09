---
title: Velja 与 macOS 浏览器识别的 Info.plist 双重声明规范
description: 解释 Velja 通过 https URL 与 public.html 文档类型交集识别浏览器的机制，规范 Glint Info.plist
  的 CFBundleDocumentTypes 与 CFBundleURLTypes 声明。
date: '2026-11-27'
---

## 现象
Glint 已在 `Resources/Info.plist` 中声明 `CFBundleURLTypes`（`http` / `https` / `glint`）并安装至 `/Applications/Glint.app`，但在 Velja 的浏览器列表及选择器中仍不可见。

## 根因
通过检查 Velja 二进制实现（`URLsForApplicationsToOpenURL:` 与 `URLsForApplicationsToOpenContentType:`）与 macOS LaunchServices 行为确认：
- Velja 并非仅凭 `https://` URL Scheme 识别浏览器，而是取 **同时支持 `https://` (`CFBundleURLTypes`) 与 `public.html` (`CFBundleDocumentTypes`)** 的应用交集。
- `Glint` 此前 `Resources/Info.plist` 仅声明了 `CFBundleURLTypes`，缺少 `CFBundleDocumentTypes`（`public.html`、`public.xhtml`），导致 `NSWorkspace.shared.urlsForApplications(toOpen: .html)` 返回结果中不包含 `/Applications/Glint.app`，从而被 Velja 过滤掉。

## 规范要求
1. 在 `Resources/Info.plist` 中同时声明：
   - `CFBundleDocumentTypes`：`CFBundleTypeName = "HTML Document"`、`CFBundleTypeRole = "Viewer"`、`LSHandlerRank = "Default"`、`LSItemContentTypes = ["public.html", "public.xhtml"]`。
   - `CFBundleURLTypes`（`http` / `https`）：显式设置 `LSHandlerRank = "Default"`。
2. 打包安装至 `/Applications/Glint.app`（注意：Velja 忽略 `~/Applications` 下的浏览器）并通过 `lsregister -f /Applications/Glint.app` 刷新注册。
3. 验证方式：执行 `NSWorkspace.shared.urlsForApplications(toOpen: URL(string: "https://example.com")!)` 与 `NSWorkspace.shared.urlsForApplications(toOpen: .html)`，确认 `/Applications/Glint.app` 同时出现在两者及其交集中。

## 交互补充（Velja `Fn` 提示）
- Velja 中按住 `Fn` 点击链接（Alternative Browser = Prompt）等同于直接唤起 `velja://open?url=<percent-encoded>&prompt`，可直接弹出交互式浏览器选择器。
