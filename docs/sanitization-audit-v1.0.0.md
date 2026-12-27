# Historical sanitization audit / 历史脱敏复核

**[v1.0.0 research session logs](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/v1.0.0) · Reviewed / 复核于 2026-12-25**

**For citations, check each result's reference ID, title and permitted URL in the structured record.** A text excerpt may omit a result or carry a PDF label from a different operation. Some long extracts also survived the historical filter. Check the source terms before reusing third-party text.

**引用前，请从结构化记录核对每项结果的检索编号、标题和允许公开的链接。** 文本副本可能缺少整条结果，或带有其他操作的 PDF 标签。部分第三方长文也被保留下来，转载前请单独核对来源及适用条件。

| Finding / 发现 | Unit / 计数单位 | Reader impact / 阅读影响 |
|---|---|---|
| Lost references / 引用被截去 | 18 cuts in 14 fields / 14 个字段内的 18 次截短 | 39 result IDs missing from the text copy / 文本副本缺少 39 处结果编号 |
| Mislabelled local code / 本地代码误标 | 2 outputs, 4 copies / 2 段输出、4 处记录 | The PDF label gives the wrong source / PDF 标签指错来源 |
| Missed cuts / 漏截 | 14 distinct results, 17 occurrences in 12 fields / 12 个字段、17 处、去重后 14 段 | Applying the same rule separately would shorten each one / 按当年规则逐项判断均会触发截短 |

These findings can overlap on the same line. All concern **retained records**. Of 62,255 inspected records, 61,572 were retained and 683 were excluded. This note leaves the archives and checksums unchanged.

同一行可以同时出现不同问题。以上均发生在**已保留记录内部**。核对的 62,255 条记录中保留 61,572 条，整条过滤 683 条。已发布归档包及校验值保持原样。

## How to check a reference / 如何核对引用

For current citations use the [revised v1.0.1 downloads](archive-migration.md). The steps below reproduce the **v1.0.0** audit using a copy of the original unified ZIP matching the digest below. The v1.0.1 report records only the revisions.

当前引用请查阅 [v1.0.1 修订版](archive-migration.md)。下列步骤用于复核 **v1.0.0**，需使用与下方摘要一致的旧版统一日志包。v1.0.1 的报告仅记录本次修订。

In v1.0.0, `research-session-logs-public-2026-12-06/` contained `INDEX.json` and `sanitize_report.json`. The four Zenodo log ZIPs for that version omitted both files. The 77 session JSONL files matched across the two distributions.

v1.0.0 统一包的上述顶层目录内含索引和处理报告。该版 Zenodo 四个分案日志包均不含这两个文件。两种分发形式中的 77 份会话 JSONL 文件逐字节一致。

- ZIP · `research-session-logs-public-2026-12-06.zip`
- SHA-256 · `aba7987963acdeec88b6aaaee407637ac09aab75607b792e3ab41bba6435b5a6`

1. Look up the session `key` and its JSONL `path` in `INDEX.json`. Lines start at **1**, indices at **0**. / 在索引中按会话编号查找 JSONL 路径。行号从 **1** 起，数组下标从 **0** 起。
2. On the text line, read `payload.output[i].text`. Decode nested JSON where present. On the results line, inspect `payload.item.results[j]` for `ref_id`, `title` and `url` where available. Respect withheld links. / 先查文本行，必要时继续解析内层 JSON，再查结果行中可用的检索编号、标题和链接。保留原有链接占位符。
3. For a recorded cut, match the session, text line and `removedSha256` prefix in the report's `changes` array. A repeated digest can identify two copies of one output. / 已记录的截短可用会话、文本行和摘要前缀在报告中定位。同一输出的两处副本可有相同摘要。

For example, `01-03-A15` line 125 lacks two headings. Line 123 identifies them as `turn20search13` and `turn20search14` at indices 1 and 2. These records identify the sources but cannot recover the omitted wording.

例如，`01-03-A15` 第 125 行缺少两条标题，可在第 123 行下标 1、2 找到上述检索编号和来源。结构化记录不能还原被截去的原文。

## 1. Results missing from the text copy / 文本副本中缺失的结果

The initial link-restoration sample traced 17 public URL occurrences in five cuts. Counting every affected result in those same cuts gives **22 public references and two placeholders**. The wider review found **35 public references** (31 distinct URL strings), three placeholders and one error result without a URL. These counts are nested. In six of the 35 cases the URL string still occurs elsewhere in the same field.

最初从链接恢复样本追踪到五次截短中的 17 处公开引用。逐项核对这五段得到 **22 处公开引用、2 处占位符**。扩大复核后共发现 **35 处公开引用**（31 个不同网址）、3 处占位符和 1 处无网址错误结果。三组数字逐层包含。35 处中有 6 处在同一字段里仍能找到相同网址。

**R6 · Web results / 网页结果** — 15 cuts, 17 public references and one placeholder. The splitter required newlines on both sides of at least 40 hyphens. When 80 hyphens directly followed text, a later heading could become part of the preceding body. Seven RNN cuts starting with a short no-match message affected eight results. A delayed PBE result at line 264 traces back to line 253.

R6 共 15 次截短，涉及 17 处公开引用和 1 处占位符。旧规则要求至少 40 个连字符两侧都有换行。80 个连字符紧贴前文时，后续标题可能被并入前一段正文。RNN 中七段以简短的未匹配提示开头的文本牵连八项后续结果。PBE 中一项延迟返回结果在第 264 行，结构化记录要回查第 253 行。

**R7 · Mixed calls / 混合调用** — Three cuts affected 18 public references, two placeholders and one error result. A PDF operation in an outer call caused sibling outputs to be treated as PDF text. In `01-01-A03`, the 15,526-character search at line 134 was labelled `XCVerifier.pdf`. Line 141 grouped three web results under `unnamed PDF`. The second was a separate no-match result for the same paper as the first.

R7 共三次涉及检索结果的截短，影响 18 处公开引用、2 处占位符和 1 个错误结果。同一外层调用中的 PDF 读取操作导致其他子调用也被当作 PDF 处理。上述会话第 134 行的 15,526 字符检索输出被误标。第 141 行把三项网页结果整段截短，其中第二项与第一项指向同一篇论文，缺失的是一次独立的未匹配结果。

The first five rows are the original sample with corrected counts. Each `j` column lists inclusive indices on the results line. / 前五行为原样本，已补齐受影响的结果。三列 `j` 分别给出结果行中对应的下标，范围包含两端。

| Rule / 规则 | Session / 会话 | Text / 文本行 | i | Results / 结果行 | Public / 公开 j | Withheld / 占位 j | Error / 错误 j | SHA-256 prefix / 摘要前缀 |
|---|---|---:|---:|---:|---|---|---|---|
| R7 | `01-01-A03` | 134 | 3 | 133 | 1–4, 6–17 | 5, 18 | — | `142dc868` |
| R6 | `01-03-A15` | 108 | 1 | 107 | 3–4 | — | — | `afda7a89` |
| R6 | `01-03-A15` | 117 | 1 | 116 | 1 | — | — | `e042b170` |
| R6 | `01-03-A15` | 125 | 3 | 123 | 1–2 | — | — | `b8a2b0f0` |
| R6 | `04-01-A14` | 122 | 1 | 121 | 1 | — | — | `c6d55a99` |
| R7 | `01-01-A01` | 41 | 4 | 39 | — | — | 1 | `10ac4d93` |
| R6 | `01-01-A01` | 136 | 4 | 135 | 1 | — | — | `29ed018b` |
| R6 | `01-01-A01` | 264 | 3 | 253 | 1 | — | — | `9f92f708` |
| R6 | `01-01-A03` | 55 | 2 | 54 | 2 | — | — | `f6e4d4ba` |
| R7 | `01-01-A03` | 141 | 3 | 140 | 1–2 | — | — | `67269b8c` |
| R6 | `01-03-A15` | 108 | 1 | 107 | — | 6 | — | `877a8e0a` |
| R6 | `04-01` | 1817 | 1 | 1816 | 1 | — | — | `8c09d454` |
| R6 | `04-01` | 1817 | 1 | 1816 | 3 | — | — | `d77b5798` |
| R6 | `04-01-A06` | 233 | 1 | 232 | 1 | — | — | `548557b5` |
| R6 | `04-01-A06` | 233 | 1 | 232 | 3 | — | — | `c18571bd` |
| R6 | `04-01-A13` | 107 | 1 | 106 | 6–7 | — | — | `c7717195` |
| R6 | `04-01-A13` | 107 | 1 | 106 | 3 | — | — | `cc078aee` |
| R6 | `04-01-A13` | 158 | 1 | 157 | 1 | — | — | `f7daa970` |

At `01-01-A03:134`, 16 public references were affected, including indices 1, 2, 9 and 10. At `01-03-A15:108`, indices 3 and 4 were lost together. Index 6 belongs to a separate cut on that line.

`01-01-A03:134` 涉及 16 处公开引用，包括下标 1、2、9、10。`01-03-A15:108` 的下标 3 和 4 在同一次截短中缺失，下标 6 的占位符属于同一行另一次截短。

## 2. Local code attributed to a PDF / 本地代码被误标为 PDF

Two local `rg` results for `PB_local_condition_checks.py` in `01-01-A03` were shortened in both `item_completed` (`payload.item.aggregated_output`) and `custom_tool_call_output` (nested in `payload.output[1].text`). The two copies agree on the wrong source. These four records are counted separately from the web references above.

该会话中两次本地代码检索均被截短，事件和工具返回两个副本也都带有相同误标。只比对副本是否一致会漏掉此类问题。这四处记录与上面的网页引用分开统计。

| Call / 调用行 | Event / 事件行 | Return / 返回行 | Characters / 字符数 | SHA-256 prefix / 摘要前缀 | Incorrect label / 误标 |
|---:|---:|---:|---:|---|---|
| 129 | 131 | 134 | 6,820 | `9fada02a` | `XCVerifier.pdf` |
| 136 | 138 | 141 | 1,805 | `c4df7fc1` | `unnamed PDF` |

## 3. Long results that escaped R6 / 未触发 R6 的长文本

Applying the historical rule to each result separately changed the decision at **17 locations in 12 fields**. These are **14 distinct pre-cut result texts** when compared exactly, including headings. The PN4 passage occurs four times. The two NIST passages overlap but differ in length. This count of 17 is independent of the initial sample of public references.

把粘连结果逐项送入历史规则，**12 个输出字段中的 17 处**都会从保留变成截短。按截短前含标题的完整结果精确去重后为 **14 段**。PN4 的同一段出现四次。两段 NIST 文字有交叠，但长度不同。这里的 17 处与最初链接样本的 17 处统计对象不同。

- In 11 occurrences the first recognizable heading started beyond the four-character allowance. At `03-01:392`, two cache errors pushed the NVIDIA heading to offset 768. The next result for the same URL was shortened. / 11 处的首个可识别标题偏移超过 4。两条缓存错误把 NVIDIA 标题推到偏移 768 的位置，而同网址的下一项正常截短。
- At `03-01:146`, the first result qualified for retention under the archived licence lookup. Six later results inherited that decision, including independent commentary. / 另六处都在同一字段。首项按历史许可记录获准保留，后续结果也随之保留，其中包括独立评论。

**Reuse review / 复用复核** — A means there is evidence supporting reuse of some material, subject to attribution and exceptions. B requires separating identifiable paper text from other content. C means the review did not establish permission covering the whole passage. For future distributions, omit unverified long text and preserve permitted metadata. Each row is one distinct text. Character counts refer to the isolated input body.

**A** 有复用依据，仍须核对署名与例外。**B** 需分离可核实的论文文字和其他内容。**C** 未核实覆盖整段的许可。建议后续分发时省去未核准的长文，保留可公开的来源信息。每行代表一段独立文本，字符数按独立输入正文计算。

| ID | Session / 会话 | Text / 文本行 | i | Results / 结果行 | j | Reference / 检索编号 | Characters / 字符数 | Review / 复核 |
|---|---|---:|---:|---:|---:|---|---:|---|
| 01 | `02-01` | 76 | 2 | 75 | 1 | `turn2view1` | 10,177 | C |
| 02 | `03-01` | 146 | 1 | 145 | 1 | `turn10search1` | 2,407 | B |
| 03 | `03-01` | 146 | 1 | 145 | 2 | `turn10search2` | 1,584 | B |
| 04 | `03-01` | 146 | 1 | 145 | 3 | `turn10search3` | 5,441 | C |
| 05 | `03-01` | 146 | 1 | 145 | 4 | `turn10search4` | 1,954 | C |
| 06 | `03-01` | 146 | 1 | 145 | 5 | `turn10search5` | 2,470 | B |
| 07 | `03-01` | 146 | 1 | 145 | 6 | `turn10search6` | 1,265 | C |
| 08 | `03-01` | 392 | 1 | 391 | 2 | `turn16view2` | 3,090 | C |
| 09 | `04-01` | 1656 | 1 | 1655 | 1 | `turn37view1` | 8,085 | A |
| 10 | `04-01` | 1824 | 1 | 1823 | 3 | `turn57view3` | 8,809 | A |
| 11 | `04-01-A14` | 122 | 1 | 120 | 3 | `turn22view3` | 2,653 | A |
| 12 | `04-01-A14` | 158 | 1 | 157 | 1 | `turn31view1` | 6,193 | C |
| 13 | `01-03-A14` | 146 | 1 | 145 | 3 | `turn32view3` | 7,047 | A |
| 14 | `01-03-A16` | 120 | 1 | 119 | 2 | `turn17view2` | 10,501 | C |

**01** also appears in `02-01-A04`, `02-01-A05` and `02-01-A06`, each at line 39, `i=2`. The child logs contain the text copy. Use the parent at line 75 for the structured result.

**01** 还出现在上述三个子会话各自的第 39 行，均为 `i=2`。子会话仅有返回文本，结构化结果请查主会话第 75 行。

### Source notes / 来源说明

- **A · 09, 11** — National Institute of Standards and Technology, Dataplot, [Exact Binomial](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm). [NIST's notice](https://www.nist.gov/copyrights-disclaimers) covers unmarked public information. Credit NIST and check third-party and software notices separately. / 两段均来自 NIST 手册。应注明出处，另查第三方内容及软件条款。
- **A · 10** — Hiromichi Suetani, [Broad onset of chaos with toroidal dynamics in finite-size random neural networks](https://doi.org/10.1063/5.0341330), *Chaos* 36, 093107, © 2026 Author(s), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) except where indicated. Check hosting-page material separately. / 论文许可有例外，平台内容另核。
- **A · 13** — Vaibhav Khanna, Bikash Kanungo, Vikram Gavini, Ambuj Tewari and Paul M. Zimmerman, [Examining the Impact of Local Constraint Violations on Energy Computations in DFT](https://doi.org/10.1002/jcc.70005), *Journal of Computational Chemistry* 46, e70005, © 2025 The Author(s). The [article](https://www.ambujtewari.com/research/khanna25examining.pdf) specifies Creative Commons Attribution. / 论文首页注明署名许可，单独标注的材料需另核。
- **B · 02, 03, 06** — Abstract text, bibliographic entries and search-page material overlap. The archived lookup lists [Chandrasekhar and Barati Farimani, arXiv:2611.13329](https://arxiv.org/abs/2611.13329) under CC BY 4.0. Verify each extract against the relevant version. Keep the withheld link in 03 withheld. / 摘要与书目、搜索页内容混杂。须核对对应的论文版本，保留 03 的链接占位符。
- **C · 01, 04, 05, 07, 08, 12, 14** — Respectively, [a journal article](https://doi.org/10.1103/PhysRevA.95.032109), three platform reviews or summaries, an [NVIDIA table](https://developer.nvidia.com/cuda/gpus) ([site terms](https://www.nvidia.com/en-us/about-nvidia/terms-of-service/)), [an arXiv page](https://arxiv.org/abs/0812.3920) and [Arb documentation](https://arblib.org/credits.html). Check each page's own content and conditions. / 分别涉及期刊论文、三段平台评议或概述、NVIDIA 表格、arXiv 页面及 Arb 文档。不能从被评论文或软件的许可推断整页的复用条件。

The logs contain tool-extracted passages. Formatting and surrounding context may differ from the originals. The review identifies four A, three B and seven C passages. **No category clears an entire page for redistribution or determines infringement.**

日志收录的是工具提取的片段，格式和上下文可能与原件不同。共 A 类四段、B 类三段、C 类七段。**这些分类既不授予整页转载许可，也不裁定侵权。**

## Method and limits / 方法与边界

An AI agent checked all 77 session files against a reconstructed input ZIP whose SHA-256 matched the source digest in the published report. The pre-edit lengths and digests matched all 125 recorded R6 web edits and 24 R7 PDF edits. The historical rules kept the first 300 characters of qualifying text over 1,200 characters. Those thresholds describe the historical process only.

AI 代理复核了 77 份会话文件。重建输入包的 SHA-256 与报告记录的源包摘要相符。已记录的 125 次 R6 和 24 次 R7 编辑均匹配截短前的字符数与摘要。历史规则对符合条件且超过 1,200 字符的文本保留开头 300 字符，这只是当时的处理参数。

The review compared pre-edit reference IDs with the surviving text and structured results. It also isolated results joined by 80 hyphens and reapplied R6 with the archived host and licence decisions to both input and public copies. The public ZIP supports checking locations, notices and surviving references. Recomputing pre-edit digests requires the prior text. The scan can miss other separator patterns and unrecognized headers. It provides no archive-wide error rate.

复核逐项比较了处理前的编号、保留文本及结构化结果，另将 80 个连字符粘连的结果拆开，对输入和公开副本按历史来源名单及许可记录重跑 R6。公开包可核对位置、截短提示和剩余引用。重算处理前摘要需要原始输入。其他分隔形式或无法识别的标题仍可能漏检，不能据此推算全库错误率。

The historical process was separate from the [fictional ReleasePrep exercise](../release-prep/README.md). [Issue #17](https://github.com/Yijia-Zhou/AgentResearchTrails/issues/17) tracks checks for future real-log workflows.

历史流程与现有的 [ReleasePrep 虚构练习](../release-prep/README.zh-CN.md) 分开。面向未来真实日志的验收要求见 [Issue #17](https://github.com/Yijia-Zhou/AgentResearchTrails/issues/17)。
