# Bio Experiment Steward · 生信实验管家

从实际单细胞与多队列公共数据实验中提炼的可复用 Skill，面向 Codex 以及支持 `SKILL.md` 的代理。包含实验交接、输入对账、供体级验证、bulk 证据边界和两个标准库小工具。当前版本 0.1.0。

## 安装与使用

把仓库中的 `skills/bio-experiment-steward/` 文件夹复制到 `~/.codex/skills/`，使 `SKILL.md` 位于 `~/.codex/skills/bio-experiment-steward/SKILL.md`。已有同名 Skill 时先比较再更新。重新打开会话后调用：

```text
$bio-experiment-steward 接续当前实验，先读项目规则和交接文件，完成当前阶段并留下复跑记录。
$bio-experiment-steward 为新疾病的单细胞与外部队列实验建立交接和输入核验流程。
$bio-experiment-steward 审查我的跨队列验证是否有受试者重叠、标签错配或证据越界；只读。
```

自动发现保持开启，纯写作和普通开发不属于该 Skill 的目标任务。项目自己的 AGENTS.md、已有阈值与用户授权优先。此包没有 DSH bundle 注册项，不会安装或改动旧插件和宿主 profile。

## 已实现

| 内容 | 能力 |
|---|---|
| SKILL 与 3 篇按需参考 | 接续与收场；GEO/矩阵/运行；单细胞、迁移和 bulk 证据 |
| `experiment_ledger.py` | 补齐缺失项目目录和交接模板；完成运行后生成 manifest；只读校验 SHA256 |
| `geo_inventory.py` | 同时列 GEO suppl 与 matrix，报告估算大小、未知大小、预算与查询失败；不下载表达文件 |
| `tests/test_helpers.py` | 合成数据测试不可覆盖、哈希变化、路径约束、目录解析与错误报告 |

工具需要 Python 3.10+，仅用标准库，无需安装 scanpy/R 才能运行。实际分析仍使用目标实验已验证的环境。CLI 参数、返回值与退出码见 [Skill](skills/bio-experiment-steward/SKILL.md)；`--help` 提供完整参数。

```powershell
python skills/bio-experiment-steward/scripts/experiment_ledger.py init --root ./demo-experiment
python skills/bio-experiment-steward/scripts/geo_inventory.py GSE12345 --max-gb 2
python -m unittest discover -s tests -v
```

manifest 是内容一致性记录，不能证明方法或结论正确。GEO CLI 退出 0 表示两目录查询完整且有文件；预算是提示，不自动下载；部分失败或无文件退出 1，输入/参数错误退出 2。

## 提炼方式与边界

参见 [来源与取舍](PROVENANCE.md)。本包提供可迁移流程与机械检查，不打包源项目的数据、未发表结果、临床标签、候选基因和绝对路径。QC、整合、分类、DE 与去卷积没有被包装成一键分析器；需在实际项目中确定设计并运行适配脚本。没有把旧项目的某个方法失败推广为算法普遍无效。
