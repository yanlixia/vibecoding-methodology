# vibecoding-methodology

一套可跨仓库、跨电脑、跨 AI coding agent 复用的 Vibecoding 开工方法论。

它不是新的业务路由器。它是一道装在机器上的通用开工闸门：在实现开始前锁事实、定验收、探风险、切垂直切片，并用真实证据过完成门。业务怎么走由仓库自己的路由决定，怎么设计由工程方法决定，怎么操作由工具 Skill 决定。

核心 Skill 是 [`skills/vibecoding-kickoff/SKILL.md`](skills/vibecoding-kickoff/SKILL.md)。

## 为什么需要它

装了 Skill 不等于 Skill 被触发，被触发也不等于流程被执行。实际项目中最常见的走偏方式是：

- 多个顶层路由同时存在，模型按关键词临时选择。
- 操作型 Skill 太容易立刻给出步骤，模型在产品路径尚未确认前就开始操作。
- 跨会话接手时，把上一轮摘要当成事实，没有重新核对仓库和现场证据。
- 澄清或评审 Skill 被读过多次，却没有形成可检查的产物。
- 单测或 Mock 通过后，被误报成真实环境完成。

这个包用四个杠杆解决这些问题：

1. **路由优先级**：领域路由先选方向，通用闸门再定完成条件，工程方法负责实现，操作配方最后调用。
2. **按风险选档**：轻量、完整、持久三档，避免小修走重流程，也避免大任务只停留在聊天里。
3. **阶段产物**：事实源、验收矩阵、平台探测、运行台账和完成证据都能被检查。
4. **环境闭环**：收口后把机械性错误变成检查、模板或回归案例，不留下空泛的“下次注意”。

## 三层放置

| 层 | 放什么 | 为什么 |
| --- | --- | --- |
| 全局机器层 | 安装 `vibecoding-kickoff` Skill | 同一套流程跨所有仓库复用 |
| 单仓库层 | `AGENTS.md` 中一小段触发指针 | 仓库事实和业务路由留在仓库；方法不复制 |
| 单任务层 | 持久档交付契约，默认 `docs/vibecoding/<task>.md` | 跨会话、跨电脑由 Git 恢复，不依赖聊天记录 |

全局安装一份，仓库只放指针，任务状态进 Git。这样换电脑时不会丢流程，升级时也不会产生多份过期规则。

## 安装

需要 Git 和 Python 3.8+。

macOS / Linux：

```bash
git clone https://github.com/yanlixia/vibecoding-methodology.git \
  ~/.local/share/vibecoding-methodology
python3 ~/.local/share/vibecoding-methodology/scripts/install.py
```

Windows PowerShell：

```powershell
git clone https://github.com/yanlixia/vibecoding-methodology.git "$HOME\vibecoding-methodology"
python "$HOME\vibecoding-methodology\scripts\install.py"
```

安装器会：

- 把 Skill 安装到 `~/.agents/skills/vibecoding-kickoff`。
- macOS / Linux 默认使用符号链接，`git pull` 后立即使用新版本。
- Windows 默认复制文件；`--copy` 也可在任意平台强制复制。
- 如果 `~/.claude/skills` 已存在，会同步一个 Claude Code 入口。
- 遇到不是本安装器管理的同名目录时拒绝覆盖；加 `--force` 会先备份再替换。

常用参数：

```bash
python3 scripts/install.py --target /custom/skills
python3 scripts/install.py --copy
python3 scripts/install.py --force
python3 scripts/install.py --no-claude
```

更新：

```bash
git -C ~/.local/share/vibecoding-methodology pull
```

符号链接安装会自动生效；复制安装需要重新运行 `install.py`（已有托管副本会自动更新）。

## 接入一个仓库

把下面这行放进仓库入口，Agent 就会在合适的时候触达 Skill：

```bash
python3 ~/.local/share/vibecoding-methodology/scripts/enable_repo.py /path/to/repo
```

脚本只在 `<!-- vibecoding-kickoff:start -->` 与 `<!-- vibecoding-kickoff:end -->` 之间维护内容，不覆盖仓库已有规则。重复执行是幂等的。

如果你的团队使用 `CLAUDE.md` 作为实际入口：

```bash
python3 ~/.local/share/vibecoding-methodology/scripts/enable_repo.py /path/to/repo \
  --file CLAUDE.md
```

模板见 [`templates/repo-agents-block.md`](templates/repo-agents-block.md)。

## 和已有流程 Skill 的关系

本包不与其他通用工程方法或业务路由争夺入口，推荐顺序固定为：

```text
仓库/领域业务路由 -> vibecoding-kickoff -> 澄清/规格/TDD/评审 -> 管理端/浏览器/发布/部署
```

同一层只保留一个主入口。多个路由同时可用时，先输出“选了哪条、为什么、本轮排除哪条”，不要把多个路由器并列猜。

更多接入和跨电脑恢复说明见
[`references/repo-integration.md`](skills/vibecoding-kickoff/references/repo-integration.md)。

## 换电脑后怎么恢复

1. 克隆代码仓库和本方法仓库。
2. 运行 `scripts/install.py`，让当前电脑的 agent 重新发现 Skill。
3. 切回任务分支；持久档任务的交付契约和证据索引随 Git 恢复。
4. 恢复时先读契约、`git status`、当前分支/MR 和最新证据，再继续下一条切片。

凭据、token、内部地址和个人机器路径不要写进交付契约或本仓库。

## 仓库结构

```text
skills/vibecoding-kickoff/
  SKILL.md                    # 唯一通用流程入口
  agents/openai.yaml          # Codex UI 元数据
  assets/delivery-contract.md # 持久契约模板
  references/
    repo-integration.md       # 路由优先级与仓库接入
    evidence-model.md         # 状态、证据与版本组合
    failure-modes.md          # 已知失效模式与回归样例
templates/repo-agents-block.md # 仓库 AGENTS 触发块
scripts/install.py             # 跨平台全局安装
scripts/enable_repo.py         # 仓库接入块管理
tests/                         # 安装器与 Skill 结构校验
```

## 验证

```bash
python3 -m unittest discover -s tests -v
```

如果本地安装了 `skill-creator`，再运行：

```bash
python3 <skill-creator>/scripts/quick_validate.py skills/vibecoding-kickoff
```

## 开源建议

公开为 MIT 仓库适合这套内容：

- 任何电脑只需克隆和安装，不依赖个人会话历史。
- 规则版本可追踪、可回滚、可接受 PR。
- 别人可以复用通用层，再在自己的仓库或 fork 里叠加公司专用路由。
- 公司内部路径、账号、平台接口和业务规则不进入通用仓库，避免泄露和分叉。

## License

MIT
