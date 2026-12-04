# Bio Experiment Steward · 精简研究工具箱

**v0.2.2** · 三个独立 Skill、三个生信检查工具，以及一个可选书目核查接入。

## 从这里开始

| 你现在要做什么 | 入口 |
|---|---|
| 实验前：确定最少该跑什么、怎么比较 | [最小实验设计](skills/research-experiment-design/SKILL.md) |
| 执行中：取数、对账、复跑和交接 | [生信实验管家](skills/bio-experiment-steward/SKILL.md) |
| 实验后：核对数字、证据和结论范围 | [结果与主张核证](skills/research-evidence-audit/SKILL.md) |

设计与核证可用于其他计算实验，生信细节保留在专类入口。每次只加载当前任务需要的能力。

## 安装与运行

Codex：把所需的整个 `skills/技能名/` 文件夹复制到 `~/.codex/skills/`，重新打开会话后调用 `$技能名`。已有同名文件先比较再更新。

DeepSeek/DSH 等：给模型提供相应 `SKILL.md`，按需补充引用文件。自动加载和执行 Python 的能力由宿主决定。

三个核心工具是 `experiment_ledger.py`、`geo_inventory.py`、`cohort_overlap.py`；Python 3.10+，仅用标准库。可选书目检查位于 `integrations/`，需单独保留。完整安装步骤、命令和使用边界见 **[使用指南](docs/usage.md)**。

## 目录与文档

| 位置 | 内容 |
|---|---|
| [skills/](skills/) | 可独立安装的入口、参考与核心工具 |
| [integrations/](integrations/) | 可选引用核查、固定上游源码与许可证 |
| [tests/](tests/) | 合成文件与模拟网络的行为测试 |
| [使用指南](docs/usage.md) | Codex / DeepSeek 接入、工具运行与验证 |
| [能力地图](docs/capabilities.md) | 触发场景、协作边界和收录标准 |
| [外部评估](docs/upstream-review.md) | 五个 GitHub 候选的比较、实测与选择理由 |
| [来源记录](docs/provenance.md) | 提炼来源、版本演进与第三方说明 |

本包管理实验流程与机械核查；实际分析需确定研究设计、数据口径和统计方法。哈希匹配、书目匹配与 ID 无交集各有适用边界，不能替代科研证据判断。未打包项目数据或固定 Agent 队伍。

## 验证与许可

```text
python -m unittest discover -s tests -v
```

本仓库原创内容见 [MIT LICENSE](LICENSE)；引用核查上游的完整声明单独保留在 [集成目录](integrations/citation-verification/NOTICE.md)。
