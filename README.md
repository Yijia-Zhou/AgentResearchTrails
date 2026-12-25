# AgentResearchTrails

Browse **77 redacted sessions** from four studies led by AI agents. PBE and PN4 produced proofs. In the C356 audit, switching to self-consistent calculations left the better-performing functional unchanged for each of 12 preselected reactions. The RNN study remains inconclusive.

本站收录四项由 AI 代理主导的研究，共 **77 个已脱敏会话**。PBE 和 PN4 得到了证明。C356 审计中，改用自洽计算后，预选的 12 条反应中每一条仍由原先误差较小的泛函胜出。RNN 研究尚无定论。

[Browse the cases / 浏览案例](https://agentresearchtrails.org/#cases) · [Text index / 文本索引](https://agentresearchtrails.org/llms.txt) · [PN4 proof guide / 证明导读](verification/pn4/PROOF.md) · [ReleasePrep / 脱敏练习](release-prep/README.md)

## What the records cover / 记录范围

The archive contains 12 main sessions and 65 sub-sessions (38,891 logical events and 61,572 raw records). The 61,572 published raw records are retained from 62,255 inspected source records; 683 records were excluded under explicit rules documented in `INDEX.json` and `README_ZH.md` inside the unified GitHub `v1.0.0` logs archive (`research-session-logs-public-2026-12-06.zip`; the four per-case Zenodo split log ZIPs do not bundle those index files): 664 repeated empty polls across all four cases — 34 PBE, 422 PN4, 200 C356, 8 RNN — plus 19 standalone Codex approval records in C356; separate setup/approval utility sessions outside the four research trails are excluded, and mixed records are kept by default. The [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer) viewer and Markdown files offer two ways to read them. Two known gaps matter for interpreting the results. PBE session 01-03 reads a note from Review B. PN4 session 02-06 reads the global certificate's README. The sessions that produced those materials are outside this archive. A `reasoning` entry can contain metadata alone. A message labelled `user` identifies the submitting role, which by itself does not establish who drafted the text. According to the publisher, topic selection, high-level planning, and multi-round prompt drafting were produced in cloud conversations with GPT-6.2 Astra and Gemini (Neon) minutes to hours before the prompts were sent to local Codex; those cloud conversations could not be exported in full and are not archived here, and no human domain experts edited prompts, proofs, or results outside the recorded workflow.

可以通过 session-analyzer 查看器或 Markdown 文件阅读 12 个主会话和 65 个子会话（38,891 个逻辑事件、61,572 条原始记录）。公开的 61,572 条原始记录保留自 62,255 条核对源记录；按 GitHub `v1.0.0` 统一日志包（`research-session-logs-public-2026-12-06.zip`）内 `INDEX.json` 及 `README_ZH.md` 明示规则（四个 Zenodo 分案日志包不含这两个索引文件）共过滤 683 条记录（四案例合计 664 条重复空轮询：PBE 34、PN4 422、C356 200、RNN 8；以及 C356 中可单独识别的 19 条 Codex 审批记录；四项研究主线之外的独立环境安装/审批辅助会话未收录，混合记录默认保留）。PBE 的 01-03 读取了审查 B 的推导说明，PN4 的 02-06 读取了全局证书的说明文件。审查 B 和云端生成证书的会话均未收录。`reasoning` 事件可能只有元数据。`user` 标签表示提交消息的角色，单凭它无法判断文本由谁起草。据发布者说明，选题、高层规划与多轮提示词系在向本地 Codex 发送指令前的几分钟至几小时内，通过云端与 GPT-6.2 Astra 及 Gemini（Neon）对话生成；因云端对话无法完整导出而未一并收录，且整个过程不存在日志外的人工领域专家修改。

The **[historical sanitization audit](docs/sanitization-audit-v1.0.0.md)** locates 39 result references missing from text copies, two local code outputs labelled as PDF text and 14 distinct passages that escaped shortening. Check the structured results before citing and the original terms before reusing third-party text. These findings concern retained records. The archives and the count of 683 excluded records are unchanged.

**[历史脱敏复核](docs/sanitization-audit-v1.0.0.md)** 列出文本副本中缺失的 39 处结果引用、被误标为 PDF 的两段本地代码输出，以及去重后 14 段漏截长文。引用前请核对结构化结果，转载第三方文字前请核对原始来源的条件。这些问题都发生在保留记录中，归档包及整条过滤的 683 条记录均未改变。

### Recorded Local Execution Profile / 本地录制执行配置

Extracted from the 77 archived `v1.0.0` rollout logs / 提取自 77 份已归档 `v1.0.0` rollout 日志：

| Field / 项目 | Recorded value / 记录值 |
|---|---|
| Local model / provider · 本地模型 | `gpt-6.2-astra` (`openai`), recorded on `273/273` `turn_context` entries across all 77 sessions |
| `reasoning_effort` · 推理强度 | `ultra` (272 turns), `xhigh` (1 turn: PN4 `[02-06]`) |
| Codex CLI | `0.171.0-alpha.13.2` (69 sessions), `0.172.0` (8 sessions: all 4 C356 + 4 PN4 incl. `[02-05]`) |
| PBE UTC span (28 sessions) | `2026-12-01 02:34 .. 15:53 UTC` |
| PN4 UTC span (28 sessions) | `2026-12-01 08:59 .. 2026-12-04 13:28 UTC` |
| C356 UTC span (4 sessions) | `2026-12-01 16:18 .. 2026-12-02 07:25 UTC` |
| RNN UTC span (17 sessions) | `2026-12-01 09:47 .. 15:35 UTC` |

*Note:* Each UTC span is the calendar interval from the earliest to latest recorded event and does **not** equal active compute time or token cost. Off-log steps are excluded from these spans (cloud GPT-6.2 Astra / Gemini (Neon) prompt chats, PBE Review B, and the PN4 global-certificate cloud session). The archived sessions (`02-07`) include the original 4 December Windows Lean build and kernel verification; the separate [14 December Windows replay of the public archive](verification/pn4/receipts/windows-replay-2026-12-14/REPLAY.md) is documented independently.  
*说明：* 上述 UTC 时间跨度仅为首尾记录事件的日历区间，不代表实际活跃计算时长或 Token 消耗；云端 GPT-6.2 Astra / Gemini（Neon）提示词对话、PBE 审查 B 及 PN4 全局证书云端生成会话等日志外步骤未计入。已归档会话（`02-07`）包含 12 月 4 日原生 Windows 原始 Lean 构建与内核核验；另行于 [12 月 14 日基于公开归档包执行的独立 Windows 重放](verification/pn4/receipts/windows-replay-2026-12-14/REPLAY.md)见独立重放报告。

## Try the review workflow / 体验脱敏与复核

[ReleasePrep](release-prep/README.md) is an offline, MIT-licensed exercise with fictional data. Try redacting a surname while preserving “Taylor series”, then check the reading copy for unintended edits. The four research archives were prepared separately. The exercise accepts only its supplied example and cannot certify real logs for publication.

[中文步骤](release-prep/README.zh-CN.md) · [人工复核练习](release-prep/docs/workshop.md) · [验证范围](release-prep/docs/checks.md)。这项离线练习只使用配套的虚构数据，演示如何替换人名、保留数学术语并复核导出结果。四项研究档案另行制作。练习通过不能证明真实日志可以安全公开。

## Repository Contents / 仓库内容

- [`site-root/`](site-root/) — Bilingual root landing page (`index.html`), top-level agent index (`llms.txt`) linking `/pbe/`, `/pn4/`, `/c356/`, and `/rnn/`, custom bilingual `404.html`, `robots.txt`, `sitemap.xml`, UTF-8 response headers (`_headers`), viewer notices (`viewer-notices.txt`), and site favicons (`favicon.svg`, `favicon.ico`).
- [`overlay/`](overlay/) — Finalized bilingual annotations (`annotations.json`, 34 reviewed entries), message translations (`translations.json`, 469 unique entries across 520 occurrences: 38 user / 57 occurrences + 431 Chinese assistant replies / 463 occurrences; see [translation revision log](docs/translation-revisions.md)), session titles (`sessions.json`, 77 English and 62 Chinese), and case groupings (`cases.json`).
- [`tools/split_case_sites.py`](tools/split_case_sites.py) — Deterministic splitter dividing the public `codex-home` logs, overlays, and `cases.json` into the four per-case static export inputs (`pbe`, `pn4`, `c356`, `rnn`).
- [`tools/build_site.py`](tools/build_site.py) and [`tools/package_site_bundle.py`](tools/package_site_bundle.py) — Rebuild the website from the public logs or package a completed static export. Both use [`tools/site-export-config.json`](tools/site-export-config.json).
- [`tools/package_zenodo_split.py`](tools/package_zenodo_split.py) — Deterministic Zenodo Option B packager producing per-case session-log and case-material ZIPs + `.sha256` sidecars (excluding `overlay/sessions.json` and filtering `overlay/translations.json` to the frozen `v1.0.0` user-message subset so `v1.0.0` log ZIPs stay byte-for-byte reproducible, and rewriting unshared PN4/RNN Google Docs/Drive links to in-package relative paths).
- [`wrangler.jsonc`](wrangler.jsonc) — Pure static configuration for Cloudflare Workers Static Assets (`./dist`).
- [`LICENSE.md`](LICENSE.md), [`LICENSE-MIT`](LICENSE-MIT), & [`CITATION.cff`](CITATION.cff) — Repository licensing split (CC BY 4.0 for docs/overlays, MIT for repository scripts/checkers/tests) and standard citation metadata.

## Four Studies / 四个研究案例

**Lean sources / Lean 源码** · [PBE derivative identities](https://github.com/Yijia-Zhou/AgentResearchProofs/tree/main/pbe) · [PN4 entropy minimum and Windows replay](https://github.com/Yijia-Zhou/AgentResearchProofs/tree/main/pn4)

**Primary problem & literature references / 原题与原始文献入口**
- **PBE**: Unpolarized PBE correlation functional ([Perdew–Burke–Ernzerhof 1996](https://doi.org/10.1103/PhysRevLett.77.3865)), adiabatic-connection local monotonicity condition $\partial_r(r^2\partial_r F_c)\ge 0$ ([Pederson & Burke 2023](https://doi.org/10.1063/5.0172058) / [arXiv:2303.01766](https://arxiv.org/abs/2303.01766)), and condition C6 / density-weighted violation index EVI & Fig. 3 molecular tests ([Khanna et al. 2025](https://doi.org/10.1002/jcc.70005) / [arXiv:2403.14073](https://arxiv.org/abs/2403.14073)).
- **PN4**: [Open Quantum Problems PN4](https://openquantumproblems.com/np/PN4) · [Proof and provenance / 证明与来源](verification/pn4/README.md) · [Proof guide / 证明导读](verification/pn4/PROOF.md) · [Reproduction instructions / 复核步骤](verification/pn4/REPRODUCE.md) · [Archive errata / 存档勘误](verification/pn4/ERRATA.md).
- **C356**: Exchange–correlation functionals C356, C2, and control O159 from [Chandrasekhar & Barati Farimani (arXiv:2611.13329)](https://arxiv.org/abs/2611.13329) and [BaratiLab/DFT_functional_agentic_searcher](https://github.com/BaratiLab/DFT_functional_agentic_searcher).
- **RNN**: Finite-size Lyapunov spectrum near coupling onset of chaos ($g \approx 1$) in random $\tanh$ networks ([Sompolinsky–Crisanti–Sommers 1988](https://doi.org/10.1103/PhysRevLett.61.259); [Clark arXiv:2610.12426](https://arxiv.org/abs/2610.12426); [Wang & Dai arXiv:2610.14922](https://arxiv.org/abs/2610.14922); [Suetani 2026](https://doi.org/10.1063/5.0341330)).

The [PN4 provenance note](verification/pn4/README.md#provenance-and-scope) describes how this investigation used earlier results from the Open Quantum Problems project led by Jean-Philippe Bruneton. The two projects used separate certificates. We make no publication-priority claim. The note also describes the roles of GPT-6.2 Astra and Codex in PN4.

PN4 的前期探索使用了 Jean-Philippe Bruneton 主导的 Open Quantum Problems 项目此前取得的结果。双方使用不同的证书。我们不主张发表优先权。上方来源说明也记录了 GPT-6.2 Astra 和 Codex 在 PN4 中的分工。

| Case | Outcome | Sessions | Zenodo Concept DOI | Key Verification & Scope Boundary |
|---|---|---|---|---|
| **PBE** (`/pbe/`) | Proof / 证明 | 28 (3 main + 25 sub) | [`10.5281/zenodo.25047151`](https://doi.org/10.5281/zenodo.25047151) | Resolves the sign split on the PBE local monotonicity condition $Q=r_s F_c''+2F_c'\ge 0$ (condition C6): 192-bit Arb opposite-sign certification (fixed $s$ vs. fixed $\sigma=\lvert\nabla\rho\rvert^2$), 173,149-leaf interval certificate ($Q_s > 10^{-6}$; Review B raised to `3/8000` outside these logs), clean-directory minimal replay, and Lean 4 identity formalization. Density-weighted violation index (EVI) attribution is scoped to rebuilt H₂ only. |
| **PN4** (`/pn4/`) | Proof / 证明 | 28 (7 main + 21 sub) | [`10.5281/zenodo.25047013`](https://doi.org/10.5281/zenodo.25047013) | Refutation of 33 double-precision "counterexamples" via outward rounding, ≤3-component proof (1,283 leaves), cross-basis double-zero & single-zero hyperplanes, independent audit of the global certificate (`V₅`), and Lean 4 kernel check of the bound and 300 equality rays. Session `02-06` reads the certificate documentation after generation in a separate, unarchived cloud session. The 4 December Windows build covered 6,584,630 leaves and 821 tree modules. |
| **C356** (`/c356/`) | Null-result audit / 零结果审计 | 4 (1 main + 3 sub) | [`10.5281/zenodo.25047871`](https://doi.org/10.5281/zenodo.25047871) | Audits C356 vs. C2 from `arXiv:2611.13329`: CPU audit confirms the validation-vs-test ranking flip across two non-covalent families, plus self-consistent T4/CUDA 12 trials (with O159 H₂ control) across 12 preselected reactions: self-consistency changes none of the 12 winners relative to fixed density (strictly scoped to those 12 reactions). |
| **RNN** (`/rnn/`) | Inconclusive / 未定论 | 17 (1 main + 16 sub) | [`10.5281/zenodo.25047984`](https://doi.org/10.5281/zenodo.25047984) | Three rounds (`N = 64/128`, extended to `T = 8,192`) finding no robust positive Lyapunov exponent near coupling onset `g ≤ 1.15`, tracing seed 4's positive verdict to its initial segment, and deferring `N = 2048`. Includes blind readability review and a CRLF line-ending hash correction. |

## Release Artifacts / 发行包与校验

Large archival bundles are published on **Zenodo** (per-case Option B records aggregated in the [**AgentResearchTrails** Zenodo Community](https://zenodo.org/communities/agentresearchtrails)) alongside unified **GitHub Releases** mirrors (outside git history):

### Zenodo Community & Per-Case DOI Datasets

- **Zenodo Community**: https://zenodo.org/communities/agentresearchtrails (CC BY 4.0; authored verification scripts and Lean 4 code also reusable under MIT)

| Case | Concept DOI (All Versions) | `v1.0.0` Record & DOI | Session-Log ZIP (`agentresearchtrails-<case>-logs-2026-12-06.zip`) | Case-Material ZIP (`agentresearchtrails-<case>-materials-2026-12-09.zip`) |
|---|---|---|---|---|
| **PBE** | [`10.5281/zenodo.25047151`](https://doi.org/10.5281/zenodo.25047151) | [`10.5281/zenodo.25047152`](https://doi.org/10.5281/zenodo.25047152) (`25047152`) | `4,298,120` B · `6f5dba9aee099110f6ca8c8161e4fe802752b9b623d0aad4a53541e547d2d7e8` | `440,732,524` B · `80723d2fcfc9282bf69bb01ed77584d4e50b788078403ad836b9c211d3827ba9` |
| **PN4** | [`10.5281/zenodo.25047013`](https://doi.org/10.5281/zenodo.25047013) | [`10.5281/zenodo.25047014`](https://doi.org/10.5281/zenodo.25047014) (`25047014`) | `8,075,416` B · `f34242b4105d022359475866748477e7abcb469b04464051e1b828aafd844d1f` | `91,474,024` B · `7c456df7d95bd5e758fdcbbc487186da82884ca29b8a03cd8a2630cecc10c4d5` |
| **C356** | [`10.5281/zenodo.25047871`](https://doi.org/10.5281/zenodo.25047871) | [`10.5281/zenodo.25047872`](https://doi.org/10.5281/zenodo.25047872) (`25047872`) | `2,714,679` B · `4e641396bd1647c6bc27c3352df3bfb1cf91486c2aabfb282124bb9b093cf243` | `236,048,175` B · `f16e07fe881727d78d61d825b6ce30972e93854f310c55aa10c48faa409ca4e6` |
| **RNN** | [`10.5281/zenodo.25047984`](https://doi.org/10.5281/zenodo.25047984) | [`10.5281/zenodo.25047985`](https://doi.org/10.5281/zenodo.25047985) (`25047985`) | `4,931,095` B · `e1817674d5ec500223b96ba5859c77ed782c6ac4e64d5ff4fe0e5eecf9e96269` | `257,062,968` B · `cdd052cb73d7c792d004fa917f7a05afadf6e29c040bb23826952d406518faea` |

*(Each Zenodo record also includes `.sha256` sidecars; `pn4` and `rnn` material bundles apply the 2026-12-10 relative-link revision replacing unshared Google Docs/Drive links with in-package relative paths while leaving all inner archives byte-for-byte identical to GitHub Release `v1.0.0`.)*

### Unified GitHub Release Mirror

- **Release [`v1.0.0`](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/v1.0.0)**:
  - `research-session-logs-public-2026-12-06.zip` (20,231,740 bytes, 77 sessions: 12 main + 65 sub-sessions; 38,891 logical events; 61,572 raw records)
    - SHA-256: `aba7987963acdeec88b6aaaee407637ac09aab75607b792e3ab41bba6435b5a6`
    - Direct download: https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.0/research-session-logs-public-2026-12-06.zip
  - `case-materials-public-2026-12-09.zip` (1,025,372,535 bytes / ~977.9 MiB, 39 top-level items: 14 sanitized case archives, redaction notes, hash mapping CSV, and `.files.json`; PBE Round-3 5-part combined SHA-256 `7f17f760dc242b96d1a907a95cd325722f5daf918089adcb205cd5b2ffa7754c`)
    - SHA-256: `b6cfe63022e7f22ec20cbf24bd7e814656bce427d891148fd63d66b9d92e5159`
    - Direct download: https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.0/case-materials-public-2026-12-09.zip

## Reproducing the Static Site Build / 静态导出复现

### Rebuild from the public ZIP / 从公开日志一键重建

Run from the repository root with Python 3.11+, Git, Node 22.23.5 and npm 12.0.2. Download the [unified v1.0.0 log ZIP](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.0/research-session-logs-public-2026-12-06.zip) and provide a local clone of [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer) containing the pinned commit.

```bash
python3 tools/build_site.py \
  --logs ./research-session-logs-public-2026-12-06.zip \
  --exporter ../session-analyzer --out ./build/release --check-pinned
```

### Package an existing export / 单独打包已有站点

With a complete `dist/` tree, only Python 3.11+ and its standard library are required.

```bash
python3 tools/package_site_bundle.py --dist ./dist --out ./build/repack --check-pinned
```

Each command writes `AgentResearchTrails-dist.zip` and `AgentResearchTrails-dist.zip.sha256` to a **new** directory after verification. Use `--check-pinned` to match the deployment workflow's tag and ZIP digest. Omit it to build a local candidate for review. See [build requirements and checks](docs/reproducing-site.md) for storage, offline use and troubleshooting.

两条命令共用打包与解包校验逻辑。第一条使用本仓库的最新注释、译文和会话标题，在临时目录构建查看器。第二条直接校验并打包已有的 `dist/`。输出目录须尚不存在。保留 `--check-pinned` 可核对部署配置中的标签和整包 SHA-256，去掉该参数可生成本地候选包。两者均不会改写部署配置、发布或部署。

### Manual export steps / 手动导出步骤

1. Unpack `research-session-logs-public-2026-12-06.zip` locally (for example into `./logs`, yielding `./logs/research-session-logs-public-2026-12-06/codex-home`).
2. Split into `{pbe,pn4,c356,rnn}` using this repository's updated `./overlay` (do not reuse the older `overlay/` inside the `v1.0.0` log ZIP, which predates `sessions.json`):
   ```bash
   python3 tools/split_case_sites.py \
     --codex-home ./logs/research-session-logs-public-2026-12-06/codex-home \
     --overlay ./overlay \
     --cases ./overlay/cases.json \
     --out ./build/case-sites
   ```
   *(When reproducing the published `v1.0.0` Zenodo session-log ZIPs via `tools/package_zenodo_split.py`, `overlay/sessions.json` is automatically excluded and the frozen `v1.0.0` `annotations.json` / `translations.json` snapshots under `overlay/v1.0.0/` are filtered per case so the generated ZIPs preserve their published SHA-256 digests.)*
3. Export each case with [`Yijia-Zhou/session-analyzer`](https://github.com/Yijia-Zhou/session-analyzer) (`v0.3.0-development` @ [`a9e2eaa`](https://github.com/Yijia-Zhou/session-analyzer/commit/a9e2eaa44afe77a91d0ed6a27af597eaab492fe8)) after `npm ci` and `npm run build` in the exporter checkout (Node 22.23.5, npm 12.0.2). Exact per-case `--title`, `--description`, `--canonical-url`, `--package-url`, `--package-sha256`, and expected `dataVersion` digests are pinned in [`tools/site-export-config.json`](tools/site-export-config.json) (all flags participate in `dataVersion`, so use the exact values from that file to reproduce the release digests):
   ```bash
   # Repeat for each case in {pbe, pn4, c356, rnn} using the exact values from tools/site-export-config.json
   node /path/to/session-analyzer/server.js export-static \
     --source codex \
     --codex-home ./build/case-sites/<case>/codex-home \
     --repo /research-session-logs \
     --project-path-semantics posix \
     --agent-text \
     --overlay ./build/case-sites/<case>/overlay \
     --agent-cases ./build/case-sites/<case>/cases.json \
     --title "<cases.<case>.title>" \
     --description "<cases.<case>.description>" \
     --canonical-url "<cases.<case>.canonicalUrl>" \
     --home-url "../" \
     --home-label "AgentResearchTrails" \
     --package-url "<cases.<case>.packageUrl>" \
     --package-sha256 "<cases.<case>.packageSha256>" \
     --out ./dist/<case>
   ```
4. Copy `site-root/index.html`, `site-root/llms.txt`, `site-root/404.html`, `site-root/robots.txt`, `site-root/sitemap.xml`, `site-root/_headers`, `site-root/favicon.svg`, `site-root/favicon.ico`, and `site-root/viewer-notices.txt` to `dist/`. The latter combines the pinned viewer’s LICENSE and THIRD_PARTY_NOTICES.md. Check that the four case indexes link all 34 notes to the corresponding Markdown anchors and viewer events.
5. Run the standalone packaging command above to verify and archive the completed tree.

## Licensing, Citation & Open Attribution / 许可、引用与开放署名

- **Repository licensing**: Documentation, website copy, and publisher overlays are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); repository scripts, checkers, and tests are licensed under the [MIT License](LICENSE-MIT). See [`LICENSE.md`](LICENSE.md) for the full breakdown (including [`release-prep/LICENSE`](release-prep/LICENSE) and [`site-root/viewer-notices.txt`](site-root/viewer-notices.txt)).
- **Citation**: See [`CITATION.cff`](CITATION.cff) or cite the corresponding Zenodo Concept / `v1.0.0` DOI above.
- **Open Content Attribution / 开放许可署名**: Problem pages, research notes, and PDF excerpts from `openquantumproblems.com` (*Open Problems in Quantum Mechanics for AI Agents*, J.-P. Bruneton and contributors, https://openquantumproblems.com/) included inside the session logs are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Manual Cloudflare deployment / 手动部署

The **Deploy verified website** workflow runs only on manual dispatch from
`main`. It uses the prebuilt `site-v1.3.0` release. No build, push or PR
automatically deploys the site.

1. In Settings → Environments → `production`, restrict deployment to the
   `main` branch. Configure a required reviewer if approval is desired.
   A solo operator who dispatches and approves must allow self-review.
   Without an environment review rule, choosing production can deploy immediately
   after preflight. Set environment secrets `CLOUDFLARE_ACCOUNT_ID` and
   `CLOUDFLARE_API_TOKEN` for the existing Worker and configured domains.
2. In Actions → Deploy verified website → Run workflow, select `main`
   and `dry-run`. Check the release digest and Wrangler output. This offline
   simulation does not verify account permissions.
   To check an existing deployment, choose `verify-only` instead. This
   downloads and verifies the same release, then compares 13 public
   resources and the custom HTTP 404 page per domain byte for byte. It skips
   Wrangler and the production job, requires no Cloudflare secrets and cannot
   publish changes.
   After a successful upload followed by a failed live check, start a
   **new** verify-only run instead of rerunning the deployment job.
   HTTP errors include the URL, status and Cloudflare Ray ID if available.
3. To publish, dispatch again with `production`. Approve the environment
   request if configured. Both jobs verify the pinned ZIP and sidecar.
   The deployed homepage, favicon, llms.txt, robots.txt, sitemap.xml, custom
   404 page, four case pages and data configurations are checked on both
   domains. A failed live check may follow a successful upload. Inspect the
   Worker version and any HTML transformations or stale cache before retrying.
   Rollback is manual from the Worker's deployment history.
4. For a new release, retain both asset names. Update SITE_TAG, SITE_SHA256
   and the run name in the workflow via review, using the independently
   scanned ZIP digest. Keep the ZIP layout as files under dist/ without
   directory entries. Review wrangler.jsonc and the pinned CLI at the same time.
   The `v1.0.0` research archive stays separate.

默认只做预检。生产部署前请在 GitHub 的 production 环境设置分支限制及审批规则。
如果未设置审批，选择 production 后可能直接上线。线上检查失败不会自动回滚。

如需单独验收线上版本，请新建一次 `verify-only` 运行。它会校验发布包并比对两个域名共 26 个公开资源及自定义 HTTP 404 页面，无需 Cloudflare 凭证。若上传成功但验收失败，请勿直接重跑生产部署任务。
