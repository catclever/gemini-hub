# 项目核心知识索引

以下知识片段是大模型在开始新任务前必须优先自动阅读的上下文约束：

- **[dom-manipulation.md](./dom-manipulation.md)**: 包含该项目特有的前端 DOM 操作规范，比如处理 Lexical 富文本编辑器中零宽字符和隐形空格的踩坑经验，以及 `e.target.closest` 的层级穿透打法。
- **[cdp_direct_debugging.md](./cdp_direct_debugging.md)**: Antigravity 本地直连 CDP 端口自动化排查与状态探测规范（零人工复制调试 SOP 与探针使用）。
- **[settings-modal-viewport-slice.md](./settings-modal-viewport-slice.md)**: 浮动模态弹窗（Settings Modal）在包含块与 transform 隔离下的 1:1 全景壁纸视口切片映射规范与几何中心不变性零跳跃防抖算法。
- [Antigravity Leviosa Operational Playbook](playbook.md): Operational commands for dashboard generation, Git release, and deep archive cloud offload/restore via pve rclone alist:115.
- [Chromium Fixed 背景图层在 Split-Pane 宽度过渡动画下的栅格瓦片冻结裁切陷阱与双重根治规范](split_pane_transition_fixed_bg_clipping.md): 记录辅助分栏（aux-pane-split）在展开过渡动画（transition: width 500ms）下导致 background-attachment: fixed 发生栅格瓦片冻结、右侧呈现硬切黑边断层的底层物理机理，以及 transition-duration: 0s 与主动 resize 触发器的双重根治方案。
- [Antigravity .db 存储架构、500 上限淘汰机制与安全清理规范](antigravity_db_storage_and_pruning_spec.md): Antigravity 500-DB PruneAll 上限、.pb->.db 迁移与 CLI 分库、trajectory_metadata_blob.data Protobuf 识别字段 5/6/17 及 SQLite immutable=1 只读避坑规范
- [Antigravity archived 持久化真源与单块对话防复活规范](archived_annotation_pbtxt_sync_spec.md): Antigravity annotations/<uuid>.pbtxt archived 持久化真源与 conversations_fts 单块覆盖避坑规范
