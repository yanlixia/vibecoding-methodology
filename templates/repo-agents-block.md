<!-- vibecoding-kickoff:start -->
## Vibecoding 开工门

- 非平凡实现、跨层改动、PRD/原型落地、外部平台集成或跨会话接手前，调用 `vibecoding-kickoff`。
- 如果本仓已有业务路由 Skill，先用它选定交付路径，再进入 `vibecoding-kickoff`；同一决策不同时调用多个顶层路由。
- 跨会话或发布类任务把交付契约存放在仓库文档约定中；没有既有约定时使用 `docs/vibecoding/<task>.md`，恢复时先读契约和当前仓库证据。
- 管理端、浏览器、发布和部署类 Skill 只在交付路径写进契约后调用。
- 验收矩阵全部为 `e2e-verified`，或剩余项有证据地标为 `blocked` 时，才报告完成。
<!-- vibecoding-kickoff:end -->
