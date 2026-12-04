# Bio Experiment Steward · 精简研究工具箱

版本 **0.2.1**：通用实验设计、生信实验执行、结果与主张核证三个独立 Skill，另附三个核心 Python 工具和一个可选书目核查接入。按任务阶段分支，不把插件清单堆成一个巨大提示词。

## 我现在该用哪个

| 当前问题 | 入口 | 交付物 |
|---|---|---|
| 研究问题已有，最少该跑什么？ | [research-experiment-design](skills/research-experiment-design/SKILL.md) | 有基线、无泄漏切分、指标、失败解释与预算的实验计划 |
| 生信数据怎样取、对账、复跑和交接？ | [bio-experiment-steward](skills/bio-experiment-steward/SKILL.md) | 当前阶段可检查的产物、manifest 与下一步 |
| 数字对吗，结论能支持到哪一步？ | [research-evidence-audit](skills/research-evidence-audit/SKILL.md) | 每条关键主张的证据位置、数值核对、支持程度和修正 |

前后两个通用入口适用于机器学习及其他计算实验；生信细节留在专类入口。三者可独立使用。选题、文献、绘图与 Office 成稿按需使用已有专用能力，见 [能力地图与取舍](CAPABILITIES.md)。

GitHub 外部能力已评估五个来源，只有一个引用元数据检查模块正式接入；HPA 仅列为经过小试的可选外接。比较与未收录理由见 [GitHub 评估报告](UPSTREAM_REVIEW.md)。

可选核查命令：`python integrations/citation-verification/check_bib.py references.bib --output results/citation-audit/run01.json`。需网络、只读输入、不原地修书目；元数据匹配不证明正文主张。上游 MIT 与版权声明单独保留，详情见 [接入边界](integrations/citation-verification/NOTICE.md)。

## 安装与使用

Codex：把需要的 `skills/技能名/` 文件夹复制到 `~/.codex/skills/技能名/`，使 `SKILL.md` 直接位于其中。已有同名 Skill 时先比较再更新，保留用户修改。重新打开会话后调用：

```text
$bio-experiment-steward 接续当前实验，先读项目规则和交接文件，完成当前阶段并留下复跑记录。
$bio-experiment-steward 为新疾病的单细胞与外部队列实验建立交接和输入核验流程。
$bio-experiment-steward 审查我的跨队列验证是否有受试者重叠、标签错配或证据越界；只读。
$research-experiment-design 为新课题制定最小实验计划，先确认独立实验单位和比较对象。
$research-evidence-audit 只读核对报告关键数字与主张，列出原始证据位置和缺口。
```

自动发现保持开启，纯写作和普通开发不属于该 Skill 的目标任务。项目自己的 AGENTS.md、已有阈值与用户授权优先。此包没有 DSH bundle 注册项，不会安装或改动旧插件和宿主 profile。

DeepSeek 或其他模型：正文是普通 Markdown，聊天时提供相应 `SKILL.md` 内容，再按需补充其引用文件，Python 工具由本机运行。能读本地文件、执行 Python 的代理可读取入口并调用已授权工具。自动发现、`$技能名` 语法与执行能力取决于宿主，不能只发名称就假定模型拿到了文件。

私有仓库只发链接未必可读取，需提供文件或授权访问。`agents/openai.yaml` 仅为 Codex UI 元数据，其他宿主可忽略。文字规则不等于运行时强制保障，实际权限与用户授权优先。

## 已实现

| 内容 | 能力 |
|---|---|
| SKILL 与 3 篇按需参考 | 接续与收场；GEO/矩阵/运行；单细胞、迁移和 bulk 证据 |
| `experiment_ledger.py` | 补齐缺失项目目录和交接模板；完成运行后生成 manifest；只读校验 SHA256 |
| `geo_inventory.py` | 同时列 GEO suppl 与 matrix，报告估算大小、未知大小、预算与查询失败；不下载表达文件 |
| `cohort_overlap.py` | 只读比较两个 CSV/TSV（含 gzip）的受试者 ID；报告缺失、重复和交集；不输出 ID、不改写数据 |
| `tests/test_helpers.py` | 合成数据测试不可覆盖、哈希变化、路径约束、目录解析与错误报告 |
| `tests/test_cohort_overlap.py` | 合成元数据测试命名体系、缺失、前导零、gzip、退出码和只读行为 |

工具需要 Python 3.10+，仅用标准库，无需安装 scanpy/R 才能运行。实际分析仍使用目标实验已验证的环境。CLI 参数、返回值与退出码见 [Skill](skills/bio-experiment-steward/SKILL.md)；`--help` 提供完整参数。

```powershell
python skills/bio-experiment-steward/scripts/experiment_ledger.py init --root ./demo-experiment
python skills/bio-experiment-steward/scripts/geo_inventory.py GSE12345 --max-gb 2
python skills/bio-experiment-steward/scripts/cohort_overlap.py --left train.tsv --right test.tsv --left-id donor --right-id subject --left-namespace study-registry --right-namespace study-registry
python -m unittest discover -s tests -v
```

manifest 是内容一致性记录，不能证明方法或结论正确。GEO CLI 退出 0 表示两目录查询完整且有文件；预算是提示，不自动下载；部分失败或无文件退出 1，输入/参数错误退出 2。

`cohort_overlap` 的命名体系须有来源依据，GSM 不等于患者 ID。退出 0 是已知 ID 未观察到重叠，1 是发现重叠，2 是无法完整判断或输入错误；无匹配不证明独立。完整参数和边界见生信 Skill。

## 提炼方式与边界

参见 [来源与取舍](PROVENANCE.md)。本包提供可迁移流程与机械检查，不打包源项目的数据、未发表结果、临床标签、候选基因和绝对路径。QC、整合、分类、DE 与去卷积没有被包装成一键分析器；需在实际项目中确定设计并运行适配脚本。没有把旧项目的某个方法失败推广为算法普遍无效。

没有添加固定 Agent 队伍或自动审到通过的循环；独立复核仅在用户需要且宿主授权时启用。除明确标注并保留许可证的单个引用核查脚本外，未复制第三方插件源码或模板。文献、图表、Office 等可选协作接口不代表已完成集成实测。后续收录须能指出真实任务、现有缺口、明确触发条件与验证方式，优先合并和复用。
