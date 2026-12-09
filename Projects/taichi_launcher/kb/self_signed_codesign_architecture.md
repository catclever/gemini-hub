---
title: TaiChi 本地自签代码签名与权限持久化规范
description: 记录 TaiChi 本地自签代码签名脚本 scripts/setup_self_sign.sh、build_app.sh 证书自动探测/CI回退机制、由内向外签名顺序及
  TCC/NECP 能力边界。
date: '2026-12-07'
---

# TaiChi 本地自签代码签名与权限持久化规范

## 1. 概述与能力边界
- **解决的问题**：使用固定的本地自签代码签名证书（默认 `"TaiChi Self-Signed"`）签名 `TaiChi.app`，将 `Designated Requirement` 锚定到固定证书指纹（`identifier "com.kael.taichi" and certificate leaf = H"<sha1>"`），使本地 `build_app.sh` 重编译覆盖后无需反复重新授予 **辅助功能 (Accessibility)**、**屏幕录制 (Screen Recording)**、**AppleEvents** 等 TCC 权限。
- **不解决的问题**：
  1. 自签证书仍无 Apple Team ID，macOS 15+/26/27 `nehelper` / `NECP` 仍按 `LC_UUID` 追踪本地网络权限；`DiskMonitorManager` 必须继续使用 `NetFSMountURLAsync`（`NetAuthSysAgent` XPC），禁止引入进程内局域网探针（见 `graveyard/necp_adhoc_uuid_lan_socket_drop.md`）。
  2. 分发给未安装该私有根证书的其他 Mac 时仍会触发 Gatekeeper（需 Apple Developer ID + Notarization）。

## 2. 证书初始化 (`scripts/setup_self_sign.sh`)
- 基于系统原生 `/usr/bin/openssl` (LibreSSL) 生成 RSA-2048 自签 X.509 证书（`CA:FALSE`、`keyUsage=critical,digitalSignature`、`extendedKeyUsage=critical,codeSigning`、10 年有效期），导出 PKCS#12 并导入 `$HOME/Library/Keychains/login.keychain-db`，随后通过 `security add-trusted-cert -r trustRoot -p codeSign -k "$KEYCHAIN_PATH"` 在用户信任域中设为信任（不加 `-d`，无需 sudo）。
- 默认幂等：若钥匙串已存在同名有效代码签名身份则直接退出，传 `--force` 可强制重建。

## 3. 构建脚本集成 (`build_app.sh`)
- **身份解析优先级**：
  1. `--adhoc` 或 `CODESIGN_IDENTITY="-"` → 强制使用 Ad-hoc (`-`)。
  2. 显式传入 `--sign <identity>` / `CODESIGN_IDENTITY="<name_or_sha1>"` → 在 `security find-identity -v -p codesigning` 中校验存在性，找不到直接报错退出。
  3. 默认未指定 → 自动探测 `"TaiChi Self-Signed"`；若本地/CI 环境无该证书（例如 GitHub Actions），自动无感回退至 Ad-hoc (`-`)。
- **由内向外 (Inside-Out) 签名顺序**：
  1. 清理包内全部历史 `_CodeSignature` 目录。
  2. 先用 `codesign --force --sign "$SIGN_IDENTITY" --timestamp=none` 签名 `Contents/Resources/MediaRemoteAdapter/` 下的 `MediaRemoteAdapter.framework`、`MediaRemoteAdapterTestClient`、`mr_target`。
  3. 再签名 `Contents/Resources/TaiChi_TaiChi.bundle/Contents/Resources/Resources/MediaRemoteAdapter/` 下的对应内嵌项及 `TaiChi_TaiChi.bundle` 本身。
  4. 最后签名 `TaiChi.app` 主包并执行 `codesign --verify --deep --strict "$APP_BUNDLE"` 门禁校验。
- **保留规则**：继续遵守 `rm -f` 先删后写主二进制切换 inode、禁止向 `.app` 根目录放入未密封资源（见 `graveyard/bundle_root_unsealed_codesign_launch_162.md`），且不启用 `--options runtime` 以免影响 Perl `DynaLoader` / `MediaRemoteAdapter`。
