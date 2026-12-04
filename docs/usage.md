# 安装与使用

## 选择入口

| 现在要做什么 | 读取的文件 |
|---|---|
| 设计最小实验 | [research-experiment-design](../skills/research-experiment-design/SKILL.md) |
| 接续生信实验、取数、对账和交接 | [bio-experiment-steward](../skills/bio-experiment-steward/SKILL.md) |
| 核对结果数字与结论 | [research-evidence-audit](../skills/research-evidence-audit/SKILL.md) |

一次任务只加载需要的入口。项目自己的规则、已批准阈值与用户授权优先；已有冻结方案时不用重新规划。纯润色、绘图、Office 成稿使用已有专用能力，选择依据见 [能力地图](capabilities.md)。

## Codex

从 `skills/` 选择需要的整个文件夹，复制到 `~/.codex/skills/`。例如最终路径为 `~/.codex/skills/bio-experiment-steward/SKILL.md`。保留同目录 scripts/references；不只复制一个 Markdown。已有同名目录时先比较并保留用户修改，再更新。重新打开会话后可调用：

```text
$research-experiment-design 为当前研究问题制定最小实验计划，先确认独立实验单位和比较对象。
$bio-experiment-steward 接续当前阶段，核查进度与输入，留下可复跑产物。
$research-evidence-audit 只读核对报告关键数字与主张，列出原始证据位置和缺口。
```

自动发现保持默认开启；`agents/openai.yaml` 是 Codex 的 UI 元数据，不是额外运行的 Agent。

## DeepSeek、DSH 与其他宿主

Skill 正文是普通 Markdown。普通聊天时提供对应 `SKILL.md` 内容，再按需提供其引用文件；脚本由本机运行。能读本地文件、执行 Python 的代理可读取入口，并在已有权限内执行工具。

自动加载、`$技能名` 语法和脚本执行由宿主决定，只发技能名或仓库链接不能保证模型已取得文件。换宿主后重新确认可用工具，不沿用 Codex 专属工具名。此包没有 DSH bundle 注册项，不改宿主 profile，也不把文字指令当运行时强制保障。

## 运行工具

三个核心检查工具需要 Python 3.10+，只用标准库。实际科研分析继续使用目标项目已验证的环境。命令相对仓库根目录；在其他目录运行时给脚本绝对路径。

| 工具 | 用途 | 完整参数与边界 |
|---|---|---|
| `experiment_ledger.py` | 建目录与交接模板、登记输入输出哈希、核对文件变化 | [生信 Skill](../skills/bio-experiment-steward/SKILL.md) |
| `geo_inventory.py` | 读取 GEO suppl/matrix 清单与估算体积，不下载表达文件 | [生信 Skill](../skills/bio-experiment-steward/SKILL.md) |
| `cohort_overlap.py` | 只读比较受试者 ID，汇总重复、缺失与交集 | [受试者核查](../skills/bio-experiment-steward/references/analysis-evidence.md#受试者重叠工具) |

```text
python skills/bio-experiment-steward/scripts/experiment_ledger.py init --root ./demo-experiment
python skills/bio-experiment-steward/scripts/geo_inventory.py GSE12345 --max-gb 2
python skills/bio-experiment-steward/scripts/cohort_overlap.py --left train.tsv --right test.tsv --left-id donor --right-id subject --left-namespace study-registry --right-namespace study-registry
```

各脚本支持 `--help`。manifest 匹配不证明方法正确，ID 无交集不证明队列独立；数据口径仍需人工核查。生成的数据、results、logs 和 demo 目录在仓库 `.gitignore` 中排除。

## 可选：书目元数据核查

此能力位于 `integrations/`，独立于三个 Skill 的安装。需保留整个仓库或完整的 `integrations/citation-verification/` 目录；只安装 `skills/` 不会带入它。Python 标准库即可运行，在线查询需要网络。

```text
python integrations/citation-verification/check_bib.py references.bib --output results/citation-audit/run01.json
```

完整参数、状态、网络传输范围、上游版本和许可见 [接入说明](../integrations/citation-verification/NOTICE.md)。它核书目元数据，不核正文语义；已有专用核查工具够用时择一即可。

## 验证与维护

在仓库根目录运行：

```text
python -m unittest discover -s tests -v
```

测试使用合成文件和模拟网络，日常测试不请求外部服务。已完成的在线小试范围见 [外部评估](upstream-review.md)，不是整个科研流程或所有插件的集成认证。贡献能力之前先检查 [收录原则](capabilities.md)，来源与版本历史见 [来源记录](provenance.md)。
