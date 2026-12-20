# Translation Revision Log / 译文修订记录

This log records all post-initial edits made to [`overlay/translations.json`](../overlay/translations.json) relative to `origin/main` (`c9a7173`) so readers can trace every change beyond the original machine-translation pass. In `overlay/translations.json`, `reviewer` remains `null` because these edits were performed and source-checked by an AI agent (`Antigravity`), not a human domain reviewer. The original `sourceSha256` and `occurrences` are unchanged, and the archived transcripts remain authoritative.

本文件记录相对 `origin/main`（`c9a7173`）对 [`overlay/translations.json`](../overlay/translations.json) 所做的全部后续修订，便于读者追溯原始机译之后的每一处改动。由于修订与核对由 AI 代理（`Antigravity`）而非人工领域审校人执行，`overlay/translations.json` 中的 `reviewer` 保持为 `null`（避免查看器误标为“人工审校”）。所有条目的 `sourceSha256` 与 `occurrences` 均保持不变，原始转录日志始终是权威版本。

- **Revision date / 修订日期**：`2026-12-20`
- **Revising agent / 执行修订模型**：`Antigravity`
- **Frozen `v1.0.0` snapshot / 冻结快照**：[`overlay/v1.0.0/translations.json`](../overlay/v1.0.0/translations.json) remains byte-for-byte identical to the `v1.0.0` git tag.

## Revised Entries / 修订条目明细（共 16 条）

| `idx` | Original `model` / `date` | `sourceSha256` (prefix) | Event ID(s) | Revision Summary / 修订内容 | Source Basis / 核对依据 |
|---:|---|---|---|---|---|
| `0` | `claude-opus-5-5` / `2026-12-09` | `ad7641e64aa3` | `be05b716-...:logical:user:13` | Removed stray escaping/double-escaped brackets and fixed `\_` inside math (`\partial_{r_s}`, `Q_\sigma`). / 清理多余转义与公式内 `\_`。 | Formatting/TeX fix only; matches original PBE prompt notation. |
| `1` | `claude-opus-5-5` / `2026-12-09` | `649c6c75a746` | `a1ec2ea6-...:logical:user:13` | Resolved 1 `[?: ...]` marker: `ε*c/ε*x^unif` → `ε_c/ε_x^unif`. / 解决 1 处不确定标记。 | Original Chinese L9 shows Markdown-mangled `ε*c/ε*x^unif`; standard PBE enhancement factor definition is `F_c = ε_c / ε_x^unif`. |
| `2` | `claude-opus-5-5` / `2026-12-09` | `c589aa583c8b` | `82a5409e-...:logical:user:13` (+5 occurrences) | Fixed escaped Lean code fence, stray trailing `\\\n`, and removed redundant translator note. / 修复被转义 Lean 代码围栏、末尾多余反斜杠与冗余译注。 | Formatting cleanup only; Lean/text matches archived prompt. |
| `5` | `claude-opus-5-5` / `2026-12-09` | `cb96c6be0a4a` | `f97ea4d6-...:logical:user:13` (+1) | Fixed `0\<t<2^{-48}` → `0<t<2^{-48}` inside math. / 修复公式内 `\<`。 | TeX syntax fix (KaTeX rejects `\<`). |
| `6` | `claude-opus-5-5` / `2026-12-09` | `2ec8fd3707d0` | `b5b0b2dc-...:logical:user:14` (+2) | Resolved 2 `[?: ...]` markers: Jacobian `M_n=(1-\delta)I+\delta J\,\mathrm{diag}(1-\tanh^2 x_n)` and non-normal control `A=\begin{pmatrix}1/2&2\\0&1/2\end{pmatrix}`; fixed `\sigma\_`, `\Phi\_`. / 解决 2 处不确定标记并修复公式内 `\_`。 | Original Chinese L14 writes `J,\mathrm{diag}(...)` (export-collapsed `\,` thin space, confirmed by matrix-product context `M_1M_0`) and `\begin{pmatrix}1/2&2\0&1/2\end{pmatrix}` (export-collapsed `\\` row break, confirmed by "two diagonal magnitudes are both `1/2`, `σ_max = 1+√5/2`"). |
| `7` | `claude-opus-5-5` / `2026-12-09` | `21f3d3c6b378` | `f97ea4d6-...:logical:user:526` | Resolved 5 `[?: ...]` markers: intervals `[0,B]`, `[-\pi/5,\pi/5]`, `[0,\pi/5]`, `[1/2,1]` and product `b\,h_2(B)/B`; fixed `\_` (9×) and `\<` (2×: `0<t\le1/256`, `S<V_5`). / 解决 5 处不确定标记并修复公式内 `\_`、`\<`。 | Original Chinese L22/L35/L45 lost square brackets and `\` during export (e.g., `在 0,B 上`, `b,h_2(B)/B`, `在 -\pi/5,\pi/5`, `在 0,\pi/5`, `在 1/2,1 上`). Cross-checked mathematically: `D_b-5b=1-3b-2b^2 ≥ 0` holds on `[0,B]`; `h_2` concavity gives `b h_2(B)/B`; derivative formula `h_2(B) ln 2 / B - 10(1-2b)/D_b` matches `b·h_2(B)/B`; `h_2` decreases on `[1/2,1]`. |
| `8` | `claude-opus-5-5` / `2026-12-09` | `14ad36e80a44` | `b5b0b2dc-...:logical:user:444` (+1) | Unescaped 26 pairs of `\\(...\\)` → `\(...\)`. / 修复 26 对双重转义行内公式定界符。 | TeX delimiter fix; enables KaTeX rendering without changing math content. |
| `9` | `claude-opus-5-5` / `2026-12-09` | `2a3c908dfc25` | `b5b0b2dc-...:logical:user:794` | Unescaped 18 pairs of `\\(...\\)` → `\(...\)` and fixed `\\,` → `\,` in `[0.014919,\,0.020385]`. / 修复 18 对双重转义定界符及公式内 `\\,`。 | TeX delimiter/spacing fix only. |
| `10` | `claude-opus-5-5` / `2026-12-09` | `7844bc527b24` | `be0e9c81-...:logical:user:13` | Resolved 1 `[?: ...]` marker: `[\ell,u]\subset[0,1]`; fixed `D_{xx}`, `(F_5)_{xy}`, and `0<t<2^{-48}`. / 解决 1 处不确定标记并修复公式内 `\_`、`\<`。 | Original Chinese L10 writes `\ell,u\subset[0,1]` and subsequently refers to "left and right endpoints" ("左右端点") and "whole segment" ("整段"), confirming closed interval `[\ell,u]`. |
| `11` | `claude-opus-5-5` / `2026-12-09` | `69dc11582a10` | `3d185685-...:logical:user:13` | Resolved 2 `[?: ...]` markers: `&#x42;*\infty=I` → `B_\infty=I` and `(F_5)*{xy}` → `(F_5)_{xy}`; fixed `D_{xx}`, `\sum_{x=0}^4`, `S<V_5`, and `\binom62\,5^2=375`. / 解决 2 处不确定标记并修复公式内 `\_`、`\<`、`\\,`。 | Original Chinese L4 contains HTML-entity-escaped `$&#x42;*\infty=I$` (`&#x42;` = `B`) and `$(F_5)*{xy}=\exp(2\pi ixy/5)/\sqrt5$` (Markdown-mangled subscript `_`), matching standard MUB basis notation and `idx=7`/`idx=10`. |
| `12` | `claude-opus-5-5` / `2026-12-09` | `e77757cbb4d4` | `82a5409e-...:logical:user:1183` | Unescaped 2 pairs of `\\(...\\)` → `\(...\)`. / 修复 2 对双重转义行内公式定界符。 | TeX delimiter fix only. |
| `18` | `claude-opus-5-5` / `2026-12-09` | `4af9e38db5f5` | `e2170f6f-...:logical:user:13` | Unescaped 20 pairs of `\\(...\\)` → `\(...\)` and fixed `S\<V_5` → `S<V_5`. / 修复 20 对双重转义定界符及公式内 `\<`。 | TeX delimiter/syntax fix only. |
| `24` | `claude-opus-5-5` / `2026-12-09` | `42348c14e696` | `6677b976-...:logical:user:41` | Translated leftover CJK placeholder `<原始第四轮ZIP>` → `<original-round4-ZIP>` and removed redundant parenthetical note. / 翻译残留中文占位符。 | Placeholder translation only. |
| `26` | `claude-opus-5-5` / `2026-12-09` | `bba47acdce78` | `6677b976-...:logical:user:112` | Same placeholder fix as `idx=24`. / 同 `idx=24`。 | Placeholder translation only. |
| `147` | `antigravity-agent` / `2026-12-11` | `0ad95afe8ea8` | `7d0a3a9e-...:logical:assistant:5134` | Translated leftover CJK placeholder `<固定版本 packages 的绝对路径>` → `<absolute-path-to-pinned-packages>`. / 翻译残留中文占位符。 | Placeholder translation only. |
| `389` | `antigravity-agent` / `2026-12-11` | `c3c06cc7114c` | `48053e9a-...:logical:assistant:1300` | Translated leftover CJK placeholder `<生成时输出的SHA256>` → `<generated-SHA256>`. / 翻译残留中文占位符。 | Placeholder translation only. |

*(Literal filename `连续带.md` in `idx=278` is intentionally preserved untranslated.)*

## Automated Math Verification / 自动公式校验

All 469 entries in `overlay/translations.json` were scanned with `session-analyzer`'s `codexMarkdownRenderer()` and KaTeX `0.19.1` (`throwOnError: true`, `trust: false`):
- **Math expressions recognized**: `748` (up from `682` before fixing the 66 double-escaped `\(...\)` pairs).
- **Double-escaped delimiters (`\\(`, `\\)`, `\\[`, `\\]`)**: `0`.
- **Broken inner escapes (`\_`, `\<`, `\>`, `\\,`)**: `0`.
- **KaTeX parse errors**: `0`.
