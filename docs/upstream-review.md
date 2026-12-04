# GitHub 候选评估与接入决定

评估日：2026-12-04。对象是现有 IPF 单细胞、多队列验证及后续计算研究；原则是补具体缺口，不整包安装。维护信息为当天 GitHub API 快照，不是质量评分；仓库 README 中的用户量和验证宣传未作为已证实事实。

## 结论

**正式接入一个引用核查小模块；HPA 保留为经过小试的可选外接；其他暂不加入运行依赖。** 核心仍是三个 Skill。本轮没有修改生信环境、安装完整技能包、运行研究数据分析或上传项目基因/患者数据。

| 候选 | 实际检查与维护快照 | 对本项目的价值、缺口与决定 |
|---|---|---|
| [KalarisLabs/research-agent-skills](https://github.com/KalarisLabs/research-agent-skills) | 未归档；2026-12-03 最近推送；读取 LICENSE、citation-verification 入口及 508 行核查脚本；LICENSE 是 MIT 并附第三方声明 | **只接入引用元数据核查脚本**。Python 标准库，适配 3.10；可补跨模型可复跑 `.bib` 检查。原脚本零条核查也可 exit 0、缺字段仍可能 verified，故另加入口拒绝空核查和缺字段；不提供原地改写。不是重新引入其 280+ Skill 或多代理流水线 |
| [google-deepmind/science-skills](https://github.com/google-deepmind/science-skills) | 未归档；2026-11-10 最近推送；Apache-2.0；读取 HPA/Reactome 入口和两个 CLI、数据库条款索引 | **HPA 候选外接，暂不复制代码**。能补组织/蛋白定位背景核查，依赖 polite-http/uv；TP53 查询与无结果路径实测通过。正常组织 IHC 背景不是 IPF 差异或外部独立验证。Reactome 适合机制查询，但该 CLI 未提供自定义受测基因背景参数，不当作本课题默认 ORA 验证器 |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 旧名 claude-scientific-skills 已跳转；未归档；2026-11-30 最近推送；查看 scanpy 和 pathway-enrichment 入口及目录 | **保留离线通路分析候选，当前不安装**。相关入口明确要求 Python 3.12+，与你的 Python 3.10/scanpy 1.11.5 环境不匹配。通路模块支持显式背景、本地 GMT 等有价值边界，未来真要跑富集时在单独环境测试；不因收录而升级现有环境。仓库总许可 MIT，scanpy 叶模块声明 BSD-3-Clause，应按所选文件核查 |
| [GPTomics/bioSkills](https://github.com/GPTomics/bioSkills) | **已归档**；最后推送 2026-08-15；MIT；查看 pathway-analysis 目录与 go-enrichment 入口 | **参考，不安装**。背景集合、方向及 ID 映射等经验有用，但入口含多个跨 Skill 依赖及具体版本/经验阈值；归档后兼容性需自行维护。已有执行规则能覆盖不少原则，不能整包当持续维护能力 |
| [boheling/deltasci](https://github.com/boheling/deltasci) | 未归档；2026-11-22 最近推送；MIT；读取 README、pyproject、verify.py 和 audit/support.py | **暂缓**。元数据核查可用，但与已选模块重叠；核心还需 pydantic/tomli，MCP 可选 SDK。所谓 claim support 源码是关键词重叠启发式，不能当全文语义支持证明；现有结果核证入口已保留人工/模型读原文判断。没有运行或评测其完整引擎 |

## 固定版本与复现

| 仓库 | 本次检查的提交 |
|---|---|
| KalarisLabs/research-agent-skills | `28c7166961126d29363471e29d3bec9008997724` |
| google-deepmind/science-skills | `370f8f33e5bb27dffe8289ea9bdec436686613ce` |
| K-Dense-AI/scientific-agent-skills | `4c84072e38c381581b8217a314211d24cc20a4d3` |
| GPTomics/bioSkills | `d91ed3d563019e649dc854c56ccd62551359488a` |
| boheling/deltasci | `53c0d3daa923e511fd913f30d52b235c92fca1e0` |

### 已接入：书目元数据核查

见 [接入说明与已知限制](../integrations/citation-verification/NOTICE.md)。保留单个脚本及完整上游 LICENSE，新增只读入口；不复制其 Skill 正文或插件安装器。它只核书目元数据，不能认证被引文章支持正文主张。模糊标题、第一作者、±1 年容差及撤稿源覆盖均要在解释结果时说明。

### 可选试用：HPA

准确入口是固定提交的 [HPA Skill](https://github.com/google-deepmind/science-skills/blob/370f8f33e5bb27dffe8289ea9bdec436686613ce/skills/human_protein_atlas_database/SKILL.md)；只在需要人类基因/蛋白组织分布背景时使用，不默认进入每个实验。

如未来安装，单独保留该模块的 scripts/references，并按其 uv 和数据库条款说明处理；显式输出到项目派生结果目录，避免照抄 `/tmp/` 到 Windows；核查所查数据版本与证据类型。ID 解析有模糊回退，返回名称和输入不一致时不能自动接受。IHC 技术/抗体可靠性、正常组织与疾病队列差别需要保留。

本次只在隔离构建依赖目录测试 `hpa_cli.py`：polite-http 固定为 0.1.4，TP53 返回 ENSG00000141510，不存在的测试符号返回非零。未运行其完整组织/定位全流程，也未验证数据库全部字段。现有分析环境未安装这些依赖。

## 验证边界

在线小试只能证明当天特定路径可用。新增入口的自动测试使用合成条目和模拟网络；没有据此声称全面识别伪引、语义蕴含或所有复杂 BibTeX。未安装、未测试的候选不写成已经集成。后续更新上游时重新固定提交、检查差异、保留许可证并重跑针对性测试，不自动跟随 main。
