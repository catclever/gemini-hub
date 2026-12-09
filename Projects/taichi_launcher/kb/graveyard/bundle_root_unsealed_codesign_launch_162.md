---
title: 禁止向 .app 根目录复制未密封资源及原地覆盖可执行文件
description: 记录 build_app.sh 向 TaiChi.app 根目录复制 bundle 及原地覆盖二进制导致 codesign 失效和 Launchd
  162 报错的防坑规范。
date: '2026-11-24'
---

# 禁止向 `.app` 根目录复制未密封资源及原地覆盖可执行文件

## 1. 现象
执行 `open TaiChi.app` 时系统直接拒绝启动并报错：
`RBSRequestErrorDomain Code=5 "Launch failed." ... NSPOSIXErrorDomain Code=162 "Launchd job spawn failed"`
同时 `codesign -vvv --deep --strict TaiChi.app` 失败：
`TaiChi.app: code has no resources but signature indicates they must be present`（且 `Identifier` 退化为 `TaiChi-<hash>`，`Info.plist=not bound`）。

---

## 2. 失败原因
1. **`.app` 根目录存在未密封资源 (`unsealed contents`)**：
   - `build_app.sh` 曾将 SwiftPM 生成的 `TaiChi_TaiChi.bundle` 额外复制到 `TaiChi.app/` 根目录和 `TaiChi.app/Contents/MacOS/`。
   - `codesign --force --deep --sign - TaiChi.app` 遇到根目录非法文件会直接报错 `TaiChi.app: unsealed contents present in the bundle root` 并中止生成新签名，导致旧的 `Contents/_CodeSignature/CodeResources` 残留并与新二进制冲突。
   - 而 SwiftPM 生成的 `resource_bundle_accessor.swift` 首位候选路径就是 `Bundle.main.resourceURL`（即 `TaiChi.app/Contents/Resources/TaiChi_TaiChi.bundle`），根目录副本完全多余。
2. **原地 `cp` 覆盖运行中二进制**：
   - 未先 `rm -f` 就执行 `cp "$BIN_PATH" "$APP_BUNDLE/Contents/MacOS/"` 会复用原 vnode inode，在 macOS 27 AMFI / Launchd 下极易污染签名缓存并触发 `POSIX 162` 拒启。

---

## 3. 强制规范
1. **严格只放在 `Contents/Resources/`**：`build_app.sh` 必须清理 `TaiChi.app/$BUNDLE_NAME` 与 `TaiChi.app/Contents/MacOS/$BUNDLE_NAME`，仅保留 `TaiChi.app/Contents/Resources/$BUNDLE_NAME`。
2. **先删后写切换 inode**：拷贝可执行文件前先 `rm -f "$APP_BUNDLE/Contents/MacOS/$APP_NAME"`。
3. **清理旧签名并强制严格校验**：签名前 `rm -rf "$APP_BUNDLE/Contents/_CodeSignature"`，签名后必须执行 `codesign --verify --deep --strict "$APP_BUNDLE"` 门禁校验，失败即终止脚本。
