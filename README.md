# AgentResearchTrails

Complete, searchable AI research session trails across four AI-driven studies: **two proofs (PBE, PN4), one null-result audit (C356), and one inconclusive study (RNN)**—rendered as static interactive viewers and agent-readable Markdown indexes via [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer).

四项由 AI 代理主导完成的研究完整过程记录：**2 个证明（PBE、PN4）+ 1 个零结果审计（C356）+ 1 个未定论（RNN）**，由开源工具 [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer) 静态导出为人类可浏览时间线与 AI Agent 可直接检索的纯文本档案。

**Live Site / 在线访问**: https://agentresearchtrails.org

## Repository Contents / 仓库内容

- [`site-root/index.html`](site-root/index.html), [`site-root/llms.txt`](site-root/llms.txt), [`site-root/_headers`](site-root/_headers), [`site-root/favicon.svg`](site-root/favicon.svg), & [`site-root/favicon.ico`](site-root/favicon.ico) — Bilingual root landing page, top-level agent index linking `/pbe/`, `/pn4/`, `/c356/`, and `/rnn/`, UTF-8 response headers for `.md`/`.txt` agent surfaces, and site favicons.
- [`overlay/`](overlay/) — Finalized bilingual annotations (`annotations.json`, 34 reviewed entries), message translations (`translations.json`, 469 unique entries across 520 occurrences: 38 user / 57 occurrences + 431 Chinese assistant replies / 463 occurrences), English session titles (`sessions.json`, 77 entries), and case groupings (`cases.json`).
- [`tools/split_case_sites.py`](tools/split_case_sites.py) — Deterministic splitter dividing the public `codex-home` logs, overlays, and `cases.json` into the four per-case static export inputs (`pbe`, `pn4`, `c356`, `rnn`).
- [`tools/package_zenodo_split.py`](tools/package_zenodo_split.py) — Deterministic Zenodo Option B packager producing per-case session-log and case-material ZIPs + `.sha256` sidecars (excluding `overlay/sessions.json` and filtering `overlay/translations.json` to the frozen `v1.0.0` user-message subset so `v1.0.0` log ZIPs stay byte-for-byte reproducible, and rewriting unshared PN4/RNN Google Docs/Drive links to in-package relative paths).
- [`wrangler.jsonc`](wrangler.jsonc) — Pure static configuration for Cloudflare Workers Static Assets (`./dist`).

## Four Studies / 四个研究案例

**Lean sources / Lean 源码** · [PBE derivative identities](https://github.com/Yijia-Zhou/AgentResearchProofs/tree/main/pbe) · [PN4 entropy minimum and Windows replay](https://github.com/Yijia-Zhou/AgentResearchProofs/tree/main/pn4)

**PN4** · [English proof guide, Lean declarations and certificate replay / 英文证明、Lean 声明与证书复核](verification/pn4/README.md)

| Case | Outcome | Sessions | Zenodo Concept DOI | Key Verification & Scope Boundary |
|---|---|---|---|---|
| **PBE** (`/pbe/`) | Proof / 证明 | 28 (3 main + 25 sub) | [`10.5281/zenodo.25047151`](https://doi.org/10.5281/zenodo.25047151) | 192-bit Arb opposite-sign certification, 173,149-leaf interval certificate (`Q_s > 10⁻⁶`; Review B raised to `3/8000` outside these logs), clean-directory minimal replay, and Lean 4 identity formalization. EVI attribution is scoped to rebuilt H₂ only. |
| **PN4** (`/pn4/`) | Proof / 证明 | 28 (7 main + 21 sub) | [`10.5281/zenodo.25047013`](https://doi.org/10.5281/zenodo.25047013) | Refutation of 33 double-precision "counterexamples" via outward rounding, ≤3-component proof (1,283 leaves), cross-basis double-zero & single-zero hyperplanes, independent audit of the global certificate (`V₅`), and Lean 4 kernel check of the bound and 300 equality rays. Global certificate generation occurred in an out-of-log cloud session (`02-06`). The 4 December Windows build covered 6,584,630 leaves and 821 tree modules. The [PN4 provenance note](verification/pn4/README.md#provenance-and-scope) describes the early Open Quantum Problems results used here and the two subsequent proofs of the global minimum. |
| **C356** (`/c356/`) | Null-result audit / 零结果审计 | 4 (1 main + 3 sub) | [`10.5281/zenodo.25047871`](https://doi.org/10.5281/zenodo.25047871) | CPU audit confirming the C356/C2 validation-vs-test ranking flip across two non-covalent families, plus self-consistent T4/CUDA 12 trials across 12 preselected reactions: self-consistency changes none of the 12 winners relative to fixed density (strictly scoped to those 12 reactions). |
| **RNN** (`/rnn/`) | Inconclusive / 未定论 | 17 (1 main + 16 sub) | [`10.5281/zenodo.25047984`](https://doi.org/10.5281/zenodo.25047984) | Three rounds (`N = 64/128`, extended to `T = 8,192`) finding no robust positive Lyapunov exponent near `g ≤ 1.15`, tracing seed 4's positive verdict to its initial segment, and deferring `N = 2048`. Includes blind readability review and a CRLF line-ending hash correction. |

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

1. Unpack `research-session-logs-public-2026-12-06.zip` locally (for example into `./logs`, yielding `./logs/codex-home`).
2. Split into `{pbe,pn4,c356,rnn}` using this repository's updated `./overlay` (do not reuse the older `overlay/` inside the `v1.0.0` log ZIP, which predates `sessions.json`):
   ```bash
   python3 tools/split_case_sites.py \
     --codex-home ./logs/codex-home \
     --overlay ./overlay \
     --cases ./overlay/cases.json \
     --out ./build/case-sites
   ```
   *(When reproducing the published `v1.0.0` Zenodo session-log ZIPs via `tools/package_zenodo_split.py`, `overlay/sessions.json` is automatically excluded and `overlay/translations.json` is filtered back to the 38 frozen `v1.0.0` user-message entries so the generated ZIPs preserve their published SHA-256 digests.)*
3. Export each case with [`Yijia-Zhou/session-analyzer`](https://github.com/Yijia-Zhou/session-analyzer) (`v0.3.0-development` @ [`2c64f44`](https://github.com/Yijia-Zhou/session-analyzer/commit/2c64f4460f7b63db93da07982a6c4d96c1e0212e)) using `--agent-text`, `--overlay`, `--agent-cases`, `--title "<Case> — AgentResearchTrails"`, `--home-url "../"`, `--home-label "AgentResearchTrails"`, `--package-url` (pointing to each case's Zenodo `v1.0.0` log ZIP), and `--package-sha256` into `dist/<case>/`.
4. Copy `site-root/index.html`, `site-root/llms.txt`, `site-root/_headers`, `site-root/favicon.svg`, and `site-root/favicon.ico` to `dist/`.

## Open Content Attribution / 开放许可署名

Problem pages, research notes, and PDF excerpts from `openquantumproblems.com` (*Open Problems in Quantum Mechanics for AI Agents*, J.-P. Bruneton and contributors, https://openquantumproblems.com/) included inside the session logs are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Manual Cloudflare deployment / 手动部署

The **Deploy verified website** workflow runs only on manual dispatch from
`main`. It uses the prebuilt `site-v1.1.0` release. No build, push or PR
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
   downloads and verifies the same release, then compares 11 public
   resources per domain byte for byte. It skips Wrangler and the production
   job, requires no Cloudflare secrets and cannot publish changes.
   After a successful upload followed by a failed live check, start a
   **new** verify-only run instead of rerunning the deployment job.
   HTTP errors include the URL, status and Cloudflare Ray ID if available.
3. To publish, dispatch again with `production`. Approve the environment
   request if configured. Both jobs verify the pinned ZIP and sidecar.
   The deployed homepage, favicon, llms.txt, four case pages and data
   configurations are checked on both domains. A failed live check may
   follow a successful upload. Inspect the Worker version and any HTML
   transformations or stale cache before retrying. Rollback is manual
   from the Worker's deployment history.
4. For a new release, retain both asset names. Update SITE_TAG, SITE_SHA256
   and the run name in the workflow via review, using the independently
   scanned ZIP digest. Keep the ZIP layout as files under dist/ without
   directory entries. Review wrangler.jsonc and the pinned CLI at the same time.
   The `v1.0.0` research archive stays separate.

默认只做预检。生产部署前请在 GitHub 的 production 环境设置分支限制及审批规则。
如果未设置审批，选择 production 后可能直接上线。线上检查失败不会自动回滚。

如需单独验收线上版本，请新建一次 `verify-only` 运行。它会校验发布包并比对两个域名共 22 个资源，无需 Cloudflare 凭证。若上传成功但验收失败，请勿直接重跑生产部署任务。
