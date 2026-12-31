# The Graveyard (Negative Knowledge Index)

- [Colab + KoboldCpp + Reverse Proxy Anti-Patterns & Pitfalls](colab_koboldcpp_pitfalls.md): Post-mortem of KoboldCpp removed flags, Colab reverse-tunnel ban risk, reverse-proxy non-streaming timeouts, Python 3.15 TLS EOF errors, AI Horde vision limitation, and Yuri prompt gender locking.
- **[Pitfall]** kimi-k3.2-flash 禁传 reasoning.effort=none (HTTP 400) 且不可省略 reasoning，必须固定 reasoning.effort=minimal + max_tokens>=650 *(来源: [Master Xiaoan v2.1 State Engine & Dual-Brain Router Spec](../master_xiaoan_v21_state_and_dual_brain_spec.md))*
- **[Pitfall]** OpenRouter 路由必须开启 zdr:true 并忽略 Novita，严禁泄露 .env 中 OPENROUTER_API_KEY *(来源: [Master Xiaoan v2.1 State Engine & Dual-Brain Router Spec](../master_xiaoan_v21_state_and_dual_brain_spec.md))*
- **[Pitfall]** updated_posture 严禁写入公主瞬时手部触碰，须经 sanitize_posture 防止跨轮幽灵手穿模 *(来源: [Master Xiaoan v2.1 State Engine & Dual-Brain Router Spec](../master_xiaoan_v21_state_and_dual_brain_spec.md))*
- **[Pitfall]** wardrobe_state 保持轻量化状态记录（零复杂布料物理），预留与 zoetrope 项目的对接边界 *(来源: [Master Xiaoan v2.1 State Engine & Dual-Brain Router Spec](../master_xiaoan_v21_state_and_dual_brain_spec.md))*
