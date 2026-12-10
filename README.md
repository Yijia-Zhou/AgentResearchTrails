# AgentResearchTrails

Complete, searchable AI research session trails across four AI-driven studies: **two proofs (PBE, PN4), one null-result audit (C356), and one inconclusive study (RNN)**—rendered as static interactive viewers and agent-readable Markdown indexes via [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer).

四项由 AI 代理主导完成的研究完整过程记录：**2 个证明（PBE、PN4）+ 1 个零结果审计（C356）+ 1 个未定论（RNN）**，由开源工具 [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer) 静态导出为人类可浏览时间线与 AI Agent 可直接检索的纯文本档案。

**Live Site / 在线访问**: https://agentresearchtrails.org

## Repository Contents / 仓库内容

- [`site-root/index.html`](site-root/index.html) & [`site-root/llms.txt`](site-root/llms.txt) — Bilingual root landing page and top-level agent index linking `/pbe/`, `/pn4/`, `/c356/`, and `/rnn/`.
- [`overlay/`](overlay/) — Finalized bilingual annotations (`annotations.json`, 34 reviewed entries), user-message translations (`translations.json`, 38 entries across 57 occurrences), and case groupings (`cases.json`).
- [`tools/split_case_sites.py`](tools/split_case_sites.py) — Deterministic splitter dividing the public `codex-home` logs, overlays, and `cases.json` into the four per-case static export inputs (`pbe`, `pn4`, `c356`, `rnn`).
- [`wrangler.jsonc`](wrangler.jsonc) — Pure static configuration for Cloudflare Workers Static Assets (`./dist`).

## Four Studies / 四个研究案例

| Case | Outcome | Sessions | Key Verification & Scope Boundary |
|---|---|---|---|
| **PBE** (`/pbe/`) | Proof / 证明 | 28 (3 main + 25 sub) | 192-bit Arb opposite-sign certification, 173,149-leaf interval certificate (`Q_s > 10⁻⁶`; Review B raised to `3/8000` outside these logs), clean-directory minimal replay, and Lean 4 identity formalization. EVI attribution is scoped to rebuilt H₂ only. |
| **PN4** (`/pn4/`) | Proof / 证明 | 28 (7 main + 21 sub) | Refutation of 33 double-precision "counterexamples" via outward rounding, ≤3-component proof (1,283 leaves), cross-basis double-zero & single-zero hyperplanes, independent audit of the global certificate (`V₅`), and Lean 4 kernel check of the bound and 300 equality rays. Global certificate generation occurred in an out-of-log cloud session (documented in session `02-06`). |
| **C356** (`/c356/`) | Null-result audit / 零结果审计 | 4 (1 main + 3 sub) | CPU audit confirming the C356/C2 validation-vs-test ranking flip across two non-covalent families, plus self-consistent T4/CUDA 12 trials across 12 preselected reactions: self-consistency changes none of the 12 winners relative to fixed density (strictly scoped to those 12 reactions). |
| **RNN** (`/rnn/`) | Inconclusive / 未定论 | 17 (1 main + 16 sub) | Three rounds (`N = 64/128`, extended to `T = 8,192`) finding no robust positive Lyapunov exponent near `g ≤ 1.15`, tracing seed 4's positive verdict to its initial segment, and deferring `N = 2048`. Includes blind readability review and a CRLF line-ending hash correction. |

## Release Artifacts / 发行包与校验

Large archival bundles are published via **GitHub Releases** (outside git history):

- **Release [`v1.0.0`](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/v1.0.0)**:
  - `research-session-logs-public-2026-12-06.zip` (20,231,740 bytes, 77 sessions: 12 main + 65 sub-sessions; 38,891 logical events; 61,572 raw records)
    - SHA-256: `aba7987963acdeec88b6aaaee407637ac09aab75607b792e3ab41bba6435b5a6`
    - Direct download: https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.0/research-session-logs-public-2026-12-06.zip
  - `case-materials-public-2026-12-09.zip` (1,025,372,535 bytes / ~977.9 MiB, 39 top-level items: 14 sanitized case archives, redaction notes, hash mapping CSV, and `.files.json`; PBE Round-3 5-part combined SHA-256 `7f17f760dc242b96d1a907a95cd325722f5daf918089adcb205cd5b2ffa7754c`)
    - SHA-256: `b6cfe63022e7f22ec20cbf24bd7e814656bce427d891148fd63d66b9d92e5159`
    - Direct download: https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.0/case-materials-public-2026-12-09.zip

## Reproducing the Static Site Build / 静态导出复现

1. Unpack `research-session-logs-public-2026-12-06.zip` locally.
2. Run `python3 tools/split_case_sites.py` to split `codex-home`, `overlay/`, and `cases.json` into `{pbe,pn4,c356,rnn}`.
3. Export each case with [`Yijia-Zhou/session-analyzer`](https://github.com/Yijia-Zhou/session-analyzer) (`v0.3.0-development` @ `ed67dad`) using `--agent-text`, `--overlay`, `--agent-cases`, `--package-url`, and `--package-sha256` into `dist/<case>/`.
4. Copy `site-root/index.html` and `site-root/llms.txt` to `dist/`.

## Open Content Attribution / 开放许可署名

Problem pages, research notes, and PDF excerpts from `openquantumproblems.com` (*Open Problems in Quantum Mechanics for AI Agents*, J.-P. Bruneton and contributors, https://openquantumproblems.com/) included inside the session logs are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
