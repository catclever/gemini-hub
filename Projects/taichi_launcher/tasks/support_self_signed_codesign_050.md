---
id: support_self_signed_codesign_050
title: 支持本地自签代码签名与权限持久化
status: completed
completed_at: 2026-12-07T06:14:13.127Z
priority: medium
tags:
- build
- codesign
- macos
session: conversation://18b41b55-0948-4586-9e29-e059190499fa
---

# 支持本地自签代码签名与权限持久化

## 任务目标与背景
为 TaiChi 增加本地自签代码签名支持：
1. 新增 scripts/setup_self_sign.sh 脚本，生成并导入带 Code Signing EKU 的本地自签代码签名证书（TaiChi Self-Signed）至 login.keychain-db。
2. 更新 build_app.sh 支持 CODESIGN_IDENTITY 环境变量与自动探测自签证书，未配置证书或 CI 环境无感回退至 ad-hoc (--sign -) 签名；启用固定证书时按由内向外（inside-out）顺序重签 MediaRemoteAdapter.framework、MediaRemoteAdapterTestClient、mr_target、TaiChi_TaiChi.bundle 内嵌二进制及主 TaiChi.app，保留 fresh inode (rm -f)、Resources 隔离及 codesign --verify --deep --strict 校验门禁。
3. 同步更新 kb/playbook.md 或 README（如需要）。
参考 KB：graveyard/bundle_root_unsealed_codesign_launch_162.md, graveyard/necp_adhoc_uuid_lan_socket_drop.md, github_actions_ci_cd_release_architecture.md, playbook.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（待用户重启验收）
1. **质量与功能验证**：
   - 沙盒单元测试（`dev`）：`bash -n` 语法检查通过；LibreSSL 3.3.6 X.509 (`CA:FALSE`, `digitalSignature`, `codeSigning`) + PKCS#12 生成验证通过；inside-out 签名及身份解析逻辑 6/6 断言通过。
   - 本机实测建证：`bash /Users/kael/Projects/taichi_launcher/scripts/setup_self_sign.sh` 退出码 `0`，成功创建并信任 `0A9703F17A35AA91FAE638B1D64DB9295FF5C9D2 "TaiChi Self-Signed"`。
   - 本机实测打包：`bash /Users/kael/Projects/taichi_launcher/build_app.sh` 退出码 `0`（0.29s 编译完成），按由内向外顺序重签 `MediaRemoteAdapter.framework`、`MediaRemoteAdapterTestClient`、`mr_target`、`TaiChi_TaiChi.bundle` 及 `TaiChi.app`。
   - 签名验真：`codesign -dvvv TaiChi.app` 显示 `Authority=TaiChi Self-Signed`、`flags=0x0(none)`、`Info.plist entries=10`；`codesign -d -r - TaiChi.app` 显示 `designated => identifier "com.kael.taichi" and certificate leaf = H"0a9703f17a35aa91fae638b1d64db9295ff5c9d2"`；`codesign --verify --deep --strict --verbose=2 TaiChi.app` 返回 `valid on disk` 且 `satisfies its Designated Requirement`（退出码 `0`）。
2. **交付与环境流向**：
   - 新增脚本：[setup_self_sign.sh](file:///Users/kael/Projects/taichi_launcher/scripts/setup_self_sign.sh)
   - 修改脚本：[build_app.sh](file:///Users/kael/Projects/taichi_launcher/build_app.sh)（原文件已备份为 [build_app.sh.bak](file:///Users/kael/Projects/taichi_launcher/build_app.sh.bak)）
   - 文档与知识库：更新 [README.md](file:///Users/kael/Projects/taichi_launcher/README.md)，新增 KB `self_signed_codesign_architecture.md`。
