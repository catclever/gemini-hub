# 防坑公墓索引 (Negative Knowledge Base)

记录项目中排查过的死胡同、失败方案、反模式（Anti-Patterns）及排错教训：

- **[spa-css-variables-loss.md](./spa-css-variables-loss.md)**: SPA 路由切换时顶栏内联样式被重置导致自定义 CSS 变量丢失，需持久化校验与通用兜底锚点。
- **[kb-trigger-silent-crash-and-clipping.md](./kb-trigger-silent-crash-and-clipping.md)**: 知识注入面板一弹出即消失、内容透明且无报错的排查复盘：Strict Mode 未声明变量异常与 DOM overflow 剪裁。
- [DOM 注入兜底选择器泛匹配导致穿透至会话折叠框](dom_injection_loose_regex_and_scope_bleeding.md): 登录界面注入脚本因包含超宽正则 `/continue with google|google/i`，导致 Agent 执行带 google 关键词的工具调用时被误判并注入账号选择按钮。
- [强杀语言服务导致端口漂移与 Electron 跨域外链拦截死锁](electron_cross_port_navigation_and_ls_killing.md): 切换账号时通过 pkill 重启 Language Server 会导致端口漂移，前端 window.location.href 触发 Electron will-navigate 跨域拦截弹出系统浏览器，并导致客户端被钉死在已死旧端口。
- [内存凭据未释放与宽松匹配导致运行时串账号](in_memory_token_persistence_and_account_crosstalk.md): 切换账号未重启 Language Server 会导致 Go 进程内存持续驻留旧账号 Token 与配额单例缓存，产生严重的运行时串账号现象；同时 getActiveAccountInfo 宽松 OR 匹配存在跨文件混淆风险。
- [TaiChi Worker Base64 Query 参数未 URL 解码导致字节流移位损毁](taichi_raw_query_base64_corruption.md): TaiChi Worker 传入未解码 query 参数时直接对 Base64 做 Buffer.from 会跳过 % 并吞入 2B/2F/3D，引发 6-bit 移位与 U+FFFD 文件损毁。
- [TaiChi Worker 模块级内存状态在 nocache=1 下被清空导致分块写盘静默失效](taichi_worker_nocache_chunk_session_loss.md): TaiChi nocache=1 会重载 Worker 模块清空模块级 CHUNK_SESSIONS，导致分块保存永远停在 received=1 且返回 done:false 却被前端误判为成功。
- [跨脚本 MutationObserver 永动机死循环与全文档样式重写风暴](mutation_observer_perpetual_loop_and_style_thrashing.md): 注入脚本无条件写 textContent 与 <style>.textContent 引发跨脚本 MutationObserver 永动机死循环及同步回流风暴，导致空载 Renderer 105% CPU 与严重掉电的排查复盘与防坑铁律。
- [宽泛 :has() 嵌套 [style*=] 子串选择器引发全文档 CSS 失效扫描风暴](css_has_inline_style_invalidation_storm.md): background.js 中冗余选择器 #root div:has(> div[style*="container-type: size"] ...) 导致任意 textarea style.height 变动触发全文档失效扫描（单次 reflow 36-45ms），移除后提速约 169 倍。
- **[Pitfall]** 禁止在宽泛祖先 :has(...) 内嵌套 [style*=...] 子串选择器，会导致任意内联 style 修改触发全文档失效扫描（实测单次 reflow 高达 36-45ms） *(来源: [宽泛 :has() 嵌套 [style*=] 子串选择器引发全文档 CSS 失效扫描风暴](css_has_inline_style_invalidation_storm.md))*
