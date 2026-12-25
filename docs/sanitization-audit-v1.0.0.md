# Historical sanitization audit / 历史脱敏复核

**[v1.0.0 research session logs](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/v1.0.0) · Reviewed / 复核于 2026-12-25**

Some search results in the PBE and RNN logs have shorter excerpts than intended. One of the reviewed search outputs also carries a misleading PDF label. **When citing these results, check the structured search record for the title, source URL and reference ID.** The table below locates all 17 public URL occurrences traced in this review.

PBE 和 RNN 日志中的部分搜索结果被过度截短，其中一处搜索输出还被误标为 PDF 文本。**引用这些结果时，请从结构化搜索记录核对标题、来源链接和检索编号。** 下表列出了本次复核追溯到的全部 17 处公开链接。

## Scope / 复核范围

This review covers five passages in the unified [public logs ZIP](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.0/research-session-logs-public-2026-12-06.zip). The original sanitization process kept the first 300 characters of selected third-party texts longer than 1,200 characters. The review examined how the process chose the boundaries and sources of those texts.

本次复核检查了统一日志包中的五处文本。历史脱敏流程对适用规则且超过 1,200 字符的第三方原文保留开头 300 个字符。这次检查关注它如何确定每段原文的边界与来源。

- Archive / 文件名 `research-session-logs-public-2026-12-06.zip`
- SHA-256 `aba7987963acdeec88b6aaaee407637ac09aab75607b792e3ab41bba6435b5a6`

## Findings / 复核发现

**R6 · Web results / 网页结果**

The splitter expected a line break on each side of a row of at least 40 hyphens. In four passages, an 80-hyphen separator directly followed the preceding text. The next result's heading and URL became part of the previous body and fell beyond the retained prefix. This affected five public URL occurrences.

分段规则要求至少 40 个连字符的两端都有换行。四处文本中的 80 个连字符紧接前文，导致后续结果的标题和链接被并入上一段正文，落在保留范围之外。共涉及 5 处公开链接。

**R7 · Mixed tool output / 混合工具输出**

In PBE session `01-01-A03`, line 129 grouped a local search, a PDF reader and a web search in one call. The sanitizer used the PDF operation to classify long outputs from the whole call. On line 134 it attributed a 15,526-character search result string to `XCVerifier.pdf`. The PDF label is unreliable for that string. The cut affected 12 public URL occurrences and two link placeholders.

PBE 会话 `01-01-A03` 的第 129 行把本地检索、PDF 读取和网页搜索放在同一次调用中。脱敏程序依据其中的 PDF 读取操作，对整个调用的长输出进行分类。第 134 行有一段长 15,526 字符的搜索结果被误标为来自 `XCVerifier.pdf`，引用这段内容时不能依据该标签判断来源。这次截短涉及 12 处公开链接和 2 处链接占位符。

## Where to look / 如何定位

Use the session `key` in `INDEX.json` to find its JSONL `path`. **Lines start at 1. Array indices start at 0.** On the text line, inspect `payload.output[i].text`. On the results line, inspect `payload.item.results[j]` for `ref_id`, `title` and `url`. The listed indices cover the 17 public URL occurrences. Ranges include both endpoints.

在 `INDEX.json` 中按会话 `key` 找到对应的 JSONL 文件 `path`。**行号从 1 起算，数组下标从 0 起算。** 在文本行查看 `payload.output[i].text`，在结果行查看 `payload.item.results[j]` 的 `ref_id`、`title` 和 `url`。表中结果下标仅列出 17 处公开链接，区间包含两端。

| Rule / 规则 | Session / 会话 | Text line / 文本行 | `i` | Results line / 结果行 | `j` | `removedSha256` prefix / 摘要前缀 |
|---|---|---:|---:|---:|---|---|
| R7 | `01-01-A03` | 134 | 3 | 133 | 3–4, 6–8, 11–17 | `142dc868` |
| R6 | `01-03-A15` | 108 | 1 | 107 | 4 | `afda7a89` |
| R6 | `01-03-A15` | 117 | 1 | 116 | 1 | `e042b170` |
| R6 | `01-03-A15` | 125 | 3 | 123 | 1–2 | `b8a2b0f0` |
| R6 | `04-01-A14` | 122 | 1 | 121 | 1 | `c6d55a99` |

For example, in `01-03-A15`, two headings are missing from the text on line 125. On line 123, `results[1]` and `results[2]` identify the sources as `turn20search13` and `turn20search14`. To distinguish several cuts on the same line, match the session, text line and digest prefix in `sanitize_report.json` under `changes`.

例如，`01-03-A15` 第 125 行的文本缺少两条结果的标题。第 123 行的 `results[1]` 和 `results[2]` 分别给出检索编号 `turn20search13` 和 `turn20search14` 及对应来源。同一行可能有多处截短，可用会话编号、文本行号和摘要前缀在 `sanitize_report.json` 的 `changes` 中区分。

## Interpretation and limits / 阅读影响与局限

The structured results preserve these source references. They cannot recover the omitted wording. The counts refer to occurrences, and the five examples do not establish an archive-wide error rate. These edits occurred **within retained records**. The separate count of 683 excluded records remains unchanged, with 61,572 of 62,255 inspected records retained.

结构化结果保留了上述来源信息，无法据此还原被截去的原文。这里按链接出现次数统计，五处样例不足以推算全库误截率。上述处理发生在**已保留记录内部**。整条过滤的记录仍为 683 条，核对的 62,255 条记录中保留了 61,572 条。

An AI agent matched the lengths and SHA-256 digests of the five passages before truncation against the published report. Readers can verify the record locations, truncation notices and surviving references from the public ZIP. Recomputing the passage digests requires the pre-truncation text, which is outside the public ZIP.

本次复核由 AI 代理执行，五处截短前文本的字符数和 SHA-256 均与公开报告一致。读者可用公开 ZIP 核对记录位置、截短提示和保留下来的来源信息。重新计算这五段的摘要需要截短前的原文，公开 ZIP 未收录这些原文。

## Archive status / 档案状态

This note leaves the published archives and checksums unchanged. The historical logs were prepared separately from the [ReleasePrep exercise](../release-prep/README.md), which uses fictional data.

已发布的归档包和校验值均未改动。历史日志由当时的流程制作，[ReleasePrep 练习](../release-prep/README.zh-CN.md) 使用虚构样例。
