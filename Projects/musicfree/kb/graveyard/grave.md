# The Graveyard (Negative Knowledge Index)

- **[Pitfall]** NeteaseCloudMusicApi apicache: 并发或同毫秒调用不同接口时须使用递增序号组合唯一 timestamp，否则会串缓存。 *(来源: [网易云与 QQ 客户端级推荐歌单协议规范](../client_recommendations_protocol.md))*
- **[Pitfall]** QQ musicu.fcg RecommendFeed 使用 ct=24 仅给极简区块，须伪装客户端标识 ct=11 / cv=13020508。 *(来源: [网易云与 QQ 客户端级推荐歌单协议规范](../client_recommendations_protocol.md))*
- **[Pitfall]** QQ 10046 卡片货架偶发混入单条播客入口，需限制 songCards >= 3 并过滤非音乐货架标题。 *(来源: [网易云与 QQ 客户端级推荐歌单协议规范](../client_recommendations_protocol.md))*
