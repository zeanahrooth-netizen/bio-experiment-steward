# 可选引用核查接入

上游：[KalarisLabs/research-agent-skills](https://github.com/KalarisLabs/research-agent-skills)，固定提交 `28c7166961126d29363471e29d3bec9008997724`，文件 `skills/citation-verification/scripts/verify_citations.py`。

`upstream/verify_citations.py` 保留上游代码，`upstream/LICENSE` 保留其完整 MIT 及第三方声明。本目录 `check_bib.py` 是本仓库新增入口：拒绝空核查、缺少标题/作者/年份的条目及覆盖输入/已有输出，不提供原地 annotate。上游其他 Skill、模型代理、安装器与依赖没有引入。

## 何时调用

稿件有 `.bib`，需要可复跑地检查 DOI、标题、第一作者、年份及数据库中的撤稿/关注标记时。已有 Nature 或其他核查工具够用时不重复跑。

```text
python integrations/citation-verification/check_bib.py references.bib --output results/citation-audit/run01.json
```

从仓库根目录调用；其他目录用脚本绝对路径。Python 3.10+，标准库，无安装动作。需要网络，可能把引用标题、作者、DOI 发送给 Crossref、DataCite、OpenAlex、arXiv；适用于公开书目，不自动上传未发表稿件或私有研究内容。一次调用顺序处理条目，上游有超时与有限重试。

退出 0 是本次各条目元数据检查无待处理项；1 是有不匹配、缺字段、无法核实或查询错误；2 是无有效条目、输出不可用或输入错误。结果里 `claim_support_verified` 恒为 false；正文主张支持关系仍由证据核证入口阅读原文判断。

## 已知边界

上游模糊比较标题、只比第一作者，并允许年份相差一年；不逐个核全部作者、卷期和页码。「verified」不代表完全逐字段一致。`found-add-doi` 是候选补 DOI 建议，本入口不改书目。网络失败、索引未收录、灰色文献不可解释成伪造；撤稿标记查询也不能保证完整。

上游裸 DOI 模式只检查记录解析，没有待比对字段；不将其等同引用正确。本入口要求完整的标题、作者与年份。上游支持的 BibTeX 是轻量语法，复杂宏和特殊条目应抽样核查解析结果；不覆盖输入、不自动修正存疑条目。

## 实测

2026-12-04：公开 DOI `10.1038/nature14539` 能解析；相同 DOI 配故意错误的标题、作者及年份返回 mismatch。新增入口另经合成/模拟测试覆盖空输入、缺字段、不匹配、网络失败、禁止覆盖和只读路径；不是全文语义有效性评测。
