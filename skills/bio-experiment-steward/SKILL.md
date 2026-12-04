---
name: bio-experiment-steward
description: 组织可复跑的公共数据生信实验，处理 GEO 文件侦察、单细胞输入对账、供体级验证、单细胞与 bulk 证据边界及实验交接。适合开始、接续或审计生信计算实验；纯写作润色和普通软件开发无需启用。
license: MIT
---

# 生信实验管家

把当前实验推进到一个可检查的交付物，并让下一次实验能从文件恢复状态。支持其他疾病、组织与队列；不携带源项目的数据、候选基因或固定阈值。

## 接手与执行

1. 先读目标项目的 AGENTS.md 和进度文件，确认当前阶段、已批准口径、冻结文件和本次输出位置。若它们冲突，回查产物与修正记录；不要按文档开头的旧日期或旧流程猜进度。
2. 把一个阶段明确为输入、口径、输出与验收条件。只在缺少会影响结果的分组、阈值或验证设计时询问；已有授权继续执行。分诊与拆会话遵循项目约定；没有约定时参考 [会话交接](references/session-workflow.md)，不强制每次等待确认。
3. 对大对象先读形状、表头、类别计数、轴顺序和资源规模，只把摘要与路径带入对话。原始输入只读；下载采用临时文件、校验后首次入库，已有文件不覆盖。中间数据与结果写到派生目录。
4. 在看主结果之前保存分析集、比较对象、主要指标、切分单位、阈值、随机种子和失败判据。已锁口径的更改另存新版本并登记理由；不把当前项目的数值复制到新实验。
5. 先完成预检和一个小规模端到端运行，再跑重活。逐 run 保存结果；失败、跳过、未收敛与有效重复数都进入记录。
6. 交付时登记输入与输出、版本、命令、种子、耗时和偏差。报告包含「算了什么 / 没算成什么 / 证据边界」。更新唯一进度来源和下一步；负结果同样交付。

## 按任务读取

- GEO 侦察、矩阵读入、跨语言或内存问题：[数据与运行](references/data-runtime.md)。
- 单细胞差异、迁移、外部验证或 bulk 去卷积：[分析与证据](references/analysis-evidence.md)。
- 接续实验、预登记和收场：[会话交接](references/session-workflow.md)。

## 随附工具（Python 3.10+，仅标准库）

路径相对本 Skill 目录；在任意工作目录执行时给脚本绝对路径。它们负责机械检查，不能替代科研设计或统计分析。

```text
python scripts/experiment_ledger.py init --root /path/to/new-experiment
python scripts/experiment_ledger.py record --root /path/to/experiment --out results/run/RUN_MANIFEST.json --input data/processed/input.tsv --output results/run/result.tsv --seed 101 --package scanpy --command "python scripts/stage.py"
python scripts/experiment_ledger.py verify --root /path/to/experiment --manifest results/run/RUN_MANIFEST.json
python scripts/geo_inventory.py GSE12345 --max-gb 2
python scripts/cohort_overlap.py --left train.tsv --right test.tsv --left-id donor --right-id subject --left-namespace study-registry --right-namespace study-registry
```

`init` 仅补齐缺失的目录和交接模板，不写 AGENTS.md、不覆盖现有文件，也不替你确定分析口径。`record` 流式计算显式指定文件的 SHA256，记录环境与命令，不执行命令；manifest 不得覆盖原始数据或任何现存文件。运行结束后再 record；用 `--elapsed-seconds` 记录实测耗时。

`verify` 核查文件哈希，退出 0 表示匹配、1 表示变化或缺失；不是科学有效性认证。重新运行的校验报告写到新路径，不修改被冻结的证据。

`geo_inventory` 查询 `suppl/` 和 `matrix/` 两个目录，只读目录页，不下载表达文件。带单位大小是近似值，未知大小单列；超预算、部分查询失败和空目录不冒充成功。完整 CLI 用 `--help` 查看。

`cohort_overlap` 只读两个 CSV/TSV（含 gzip），按明确指定的受试者 ID 和命名体系核查重叠，输出计数、不输出 ID。可用于外部队列或训练/测试集；不同命名体系不能直接相交，GSM 不等于患者编号。详见 [受试者核查边界](references/analysis-evidence.md#受试者重叠工具)。

## 可迁移性的边界

供体是重复单位、轴对齐、无泄漏验证和输入可追溯等原则可迁移；疾病标签、QC 阈值、状态名单、基因面板、内存上限与具体软件版本必须重新核查。若借用旧方法或替代软件，记录实际做法，不能沿用旧工具的名称声称已完成同一方法。
