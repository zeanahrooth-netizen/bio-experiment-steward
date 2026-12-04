# 来源与取舍

提炼日期：2026-12-04。源材料是用户自有研究工作区内的项目规则、实验记录与插件实现，未读取表达矩阵或临床原始数据。这里只发布转化后的通用经验，不复制完整源文档。

| 源材料（工作区相对路径） | 提炼出的内容 |
|---|---|
| `AGENTS.md`、`tasks/SESSIONS.md` | 单一进度来源、按阶段交付、大对象只传摘要、尊重本项目分诊约定 |
| `tasks/HANDOVER.md`、`tasks/DESIGN_v2.md` | 预登记、供体级切分、组成与表达双轨、保留负结果、当前状态优先于历史路线 |
| `tasks/lessons.md` #25、#37–#47、#53–#66、#70–#73 | IDE/DLL 边界、表头和轴错位、组织核查、同患者队列重叠、比例可辨识性、bootstrap 零分布、标签顺序与线程预算 |
| `tools/dsh-ipf-mining/lib/py/geo_list.py` | 目录侦察思路；重写为独立 CLI，补 matrix 目录、小编号 bucket、未知大小与部分失败状态 |
| `scripts/s4_common.py`、`scripts/s4_r_common.R`、`tasks/METHODS.md` | 跨入口环境约束与根目录解析经验；只转化为条件性指导，未复制本机启动器 |

特意不移植：疾病专属阈值/判据、旧验证队列白名单、硬编码解释器与日期、实验结果数字、插件 profile 修改、全局自动分诊注入、异步异常内存强停器。没有修改已冻结插件。

新增：两个可移植标准库 CLI、合成数据行为测试、安装说明与 Skill 元数据。此包测试验证机械行为，不声称已在其他疾病项目或其他操作系统验证整个科研流程。

## 0.2.0 精简扩展（2026-12-04）

新增原创 `research-experiment-design` 和 `research-evidence-audit` 两个独立入口，分别处理实验前最小设计和实验后核证。将本项目预登记、基线、预算及原始证据回查经验抽象到其他计算实验，保留未知项，不强制套固定模型、种子数或输出目录。

新增标准库 `cohort_overlap.py`，将受试者/组织编号交集核查抽成显式列、显式命名体系的只读工具；以合成数据检验匹配、前导零、缺失、gzip、退出码与不改写输入，不读取源项目患者表。

盘点参照包括 ARIS 的 experiment-plan、result-to-claim、paper-claim-audit，Nature 的 nature-ref-verifier，用户已有 Vivid 绘图入口；只查看相关入口以判断能力重叠与依赖，未调用其工作流或复制正文、脚本、模板。多个核证角色合并为一个按需入口，独立复核服从宿主授权，不移植第三方固定模型路由与复杂审查门。

DSH 协作候选来自 profile 包及 bundle 清单，只读盘点，未改变插件状态。清单不等于当前可调用。文献、绘图、Office 按 [能力地图](capabilities.md) 外接，未重新分发第三方包，不声称跨宿主集成已实测。

## 0.2.1 GitHub 候选评估（2026-12-04）

本轮有选择地引入第三方代码：`integrations/citation-verification/upstream/verify_citations.py` 来自 KalarisLabs/research-agent-skills 的固定提交，完整 MIT 及第三方声明保留在同目录 LICENSE，版权与来源见 NOTICE.md。此前版本没有复制第三方代码的说明是对应历史版本事实。

新增原创 `check_bib.py` 只读入口及其测试，用来限制空核查、缺字段和原地改写等边界。其他四个外部候选只评估或小试，未重新分发其代码、Skill 和模板。源版本、实际检查范围与决定见 [GitHub 评估报告](upstream-review.md)。

## 0.2.2 目录整理（2026-12-04）

根目录 README 作为总入口；安装与用法、能力地图、来源记录及外部评估集中到 `docs/`。Skill、工具、集成与测试路径不变，未改变分析行为。旧根目录文档已移动，后续链接使用当前 docs 路径；历史版本仍可按提交查阅。
