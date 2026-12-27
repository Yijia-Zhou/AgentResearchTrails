# AgentResearchTrails

Browse **77 redacted sessions** from four studies led by AI agents. PBE and PN4 produced proofs. In the C356 audit, switching to self-consistent calculations left the better-performing functional unchanged for each of 12 preselected reactions. The RNN study remains inconclusive.

本站收录四项由 AI 代理主导的研究，共 **77 个已脱敏会话**。PBE 和 PN4 得到了证明。C356 审计中，改用自洽计算后，预选的 12 条反应中每一条仍由原先误差较小的泛函胜出。RNN 研究尚无定论。

[Browse the cases / 浏览案例](https://agentresearchtrails.org/#cases) · [Text index / 文本索引](https://agentresearchtrails.org/llms.txt) · [PN4 proof guide / 证明导读](verification/pn4/PROOF.md) · [ReleasePrep / 脱敏练习](release-prep/README.md)

## Automated access / 自动化访问

Start with [llms.txt](https://agentresearchtrails.org/llms.txt) and follow the case indexes to individual Markdown records. For bulk analysis, use the [downloadable archives](docs/archive-migration.md).

We recommend identifying your application and version in the HTTP `User-Agent` header, for example `MyResearchTool/1.0`. Some pages may return HTTP 403 (Cloudflare error 1010) when you use a library’s default `User-Agent`. You don’t need to impersonate a browser.

从 [llms.txt](https://agentresearchtrails.org/llms.txt) 进入各案例索引，即可按需读取 Markdown 记录。批量分析建议使用[离线存档](docs/archive-migration.md)。

建议在 HTTP `User-Agent` 请求头中标明应用名称和版本，例如 `MyResearchTool/1.0`。使用客户端库的默认标识访问部分页面时，可能会收到 HTTP 403（Cloudflare 错误码 1010）。无需模拟浏览器。

<details>
<summary>Python example with urllib / Python urllib 请求示例</summary>

Replace `MyResearchTool/1.0` with your application’s name and version. 请将 `MyResearchTool/1.0` 换成你的应用名称和版本。

```python
from urllib.request import Request, urlopen

request = Request(
    "https://agentresearchtrails.org/llms.txt",
    headers={"User-Agent": "MyResearchTool/1.0"},
)
with urlopen(request, timeout=15) as response:
    index = response.read().decode("utf-8")

print(index)
```

</details>

## What the records cover / 记录范围

The archive contains 12 main sessions and 65 sub-sessions (38,891 logical events and 61,572 raw records). The 61,572 published raw records are retained from 62,255 inspected source records, with 683 records excluded (664 repeated empty polls across all four cases — 34 PBE, 422 PN4, 200 C356, 8 RNN — plus 19 standalone Codex approval records in C356). Per-session source counts, exported counts, and exclusion reasons and counts are recorded in the bundled `INDEX.json` (present in `research-session-logs-public-v1.0.1.zip` and in all four per-case Zenodo `v1.0.1` split log ZIPs); `README_ZH.md` describes the archive layout, integrity checks, and revision scope; `sanitize_report.json` records changes relative to `v1.0.0` only; and `ATTRIBUTION.md` lists third-party sources and licenses for the `v1.0.1` review. As a publisher scope policy, separate setup/approval utility sessions outside the four research trails are not archived, and mixed records are kept by default. The [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer) viewer and Markdown files offer two ways to read them. Two known gaps matter for interpreting the results. PBE session 01-03 reads a note from Review B. PN4 session 02-06 reads the global certificate's README. The sessions that produced those materials are outside this archive. A `reasoning` entry can contain metadata alone. A message labelled `user` identifies the submitting role, which by itself does not establish who drafted the text. According to the publisher, topic selection, high-level planning, and multi-round prompt drafting were produced in cloud conversations with GPT-6.2 Astra and Gemini (Neon) minutes to hours before the prompts were sent to local Codex; those cloud conversations could not be exported in full and are not archived here, and no human domain experts edited prompts, proofs, or results outside the recorded workflow.

可以通过 session-analyzer 查看器或 Markdown 文件阅读 12 个主会话和 65 个子会话（38,891 个逻辑事件、61,572 条原始记录）。公开的 61,572 条原始记录保留自 62,255 条核对源记录，过滤 683 条（四案例合计 664 条重复空轮询：PBE 34、PN4 422、C356 200、RNN 8；以及 C356 中可单独识别的 19 条 Codex 审批记录）。各会话的源记录数、公开记录数及排除原因与数量见随包 `INDEX.json`（均收录于 `research-session-logs-public-v1.0.1.zip` 及全部四个 Zenodo `v1.0.1` 分案日志包）；`README_ZH.md` 说明归档结构、完整性校验与修订范围；`sanitize_report.json` 仅记录相对 `v1.0.0` 的本次修订；第三方内容的来源与许可见 `ATTRIBUTION.md`。按发布方收录范围说明，四项研究主线之外的独立环境安装/审批辅助会话未收录，混合记录默认保留。PBE 的 01-03 读取了审查 B 的推导说明，PN4 的 02-06 读取了全局证书的说明文件。审查 B 和云端生成证书的会话均未收录。`reasoning` 事件可能只有元数据。`user` 标签表示提交消息的角色，单凭它无法判断文本由谁起草。据发布者说明，选题、高层规划与多轮提示词系在向本地 Codex 发送指令前的几分钟至几小时内，通过云端与 GPT-6.2 Astra 及 Gemini（Neon）对话生成；因云端对话无法完整导出而未一并收录，且整个过程不存在日志外的人工领域专家修改。

The **[v1.0.0 sanitization audit](docs/sanitization-audit-v1.0.0.md)** documented 39 result references missing from text copies, two local code outputs labelled as PDF text, and 14 distinct passages that escaped shortening in `v1.0.0`. Revision `v1.0.1` addresses those findings along with the PBE `01-02:172–173` divergent output mirror, third-party excerpt review across 201 locations, and replacing four third-party reference PDFs in the PBE materials bundle with `references.json` metadata. See `sanitize_report.json` and `ATTRIBUTION.md` at the root of the unified and per-case `v1.0.1` log ZIPs. The 683 excluded records remain unchanged and are counted separately.

**[v1.0.0 历史脱敏复核](docs/sanitization-audit-v1.0.0.md)** 记录了 `v1.0.0` 文本副本中缺失的 39 处结果引用、被误标为 PDF 的两段本地代码输出，以及去重后 14 段漏截长文。`v1.0.1` 修订版已逐项处理上述问题及后续核查发现（包括 PBE `01-02:172–173` 两份不同物理输出镜像、201 处第三方摘录复核，以及将 PBE 材料包中的四份第三方参考 PDF 改为 `references.json` 来源与校验记录）。详见 `v1.0.1` 统一及分案日志包根目录中的 `sanitize_report.json` 与 `ATTRIBUTION.md`；整条过滤的 683 条记录保持不变并另计。

### Recorded Local Execution Profile / 本地录制执行配置

Extracted from the 77 archived `v1.0.1` rollout logs / 提取自 77 份已归档 `v1.0.1` rollout 日志：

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
- [`tools/package_logs_v101.py`](tools/package_logs_v101.py) and [`tools/build_pbe_v101.py`](tools/build_pbe_v101.py) — Deterministic `v1.0.1` unified/per-case session-log packager and PBE `v1.0.1` materials builder (replacing the 4 external reference PDFs with `references.json` and separating public vs. historical integrity verification).
- [`tools/package_zenodo_split.py`](tools/package_zenodo_split.py) — Deterministic Zenodo Option B packager for reproducing the historical `v1.0.0` per-case session-log and case-material ZIPs + `.sha256` sidecars (excluding `overlay/sessions.json` and filtering `overlay/translations.json` to the frozen `v1.0.0` user-message subset so `v1.0.0` log ZIPs stay byte-for-byte reproducible).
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
| **PBE** (`/pbe/`) | Proof / 证明 | 28 (3 main + 25 sub) | [`10.5281/zenodo.25047151`](https://doi.org/10.5281/zenodo.25047151) | Resolves the sign split on the PBE local monotonicity condition $Q=r_s F_c''+2F_c'\ge 0$ (condition C6): 192-bit Arb opposite-sign certification (fixed $s$ vs. fixed $\sigma=\lvert\nabla\rho\rvert^2$), 173,149-leaf interval certificate ($Q_s > 10^{-6}$; Review B raised to `3/8000` outside these logs), clean-directory minimal replay, and Lean 4 identity formalization. Paired EVI attribution covers rebuilt W4-11 H₂ in Round 1 and rebuilt frozen grids for H₂, N₂, and H₂O in `round2/README_ZH.md` (no extrapolation to all 96 W4-11 molecules). |
| **PN4** (`/pn4/`) | Proof / 证明 | 28 (7 main + 21 sub) | [`10.5281/zenodo.25047013`](https://doi.org/10.5281/zenodo.25047013) | Refutation of 33 double-precision "counterexamples" via outward rounding, ≤3-component proof (1,283 leaves), cross-basis double-zero & single-zero hyperplanes, independent audit of the global certificate (`V₅`), and Lean 4 kernel check of the bound and 300 equality rays. Session `02-06` reads the certificate documentation after generation in a separate, unarchived cloud session. The 4 December Windows build covered 6,584,630 leaves and 821 tree modules. |
| **C356** (`/c356/`) | Null-result audit / 零结果审计 | 4 (1 main + 3 sub) | [`10.5281/zenodo.25047871`](https://doi.org/10.5281/zenodo.25047871) | Audits C356 vs. C2 from `arXiv:2611.13329`: CPU audit confirms the validation-vs-test ranking flip across two non-covalent families, plus self-consistent T4/CUDA 12 trials (with O159 H₂ control) across 12 preselected reactions: self-consistency changes none of the 12 winners relative to fixed density (strictly scoped to those 12 reactions). |
| **RNN** (`/rnn/`) | Inconclusive / 未定论 | 17 (1 main + 16 sub) | [`10.5281/zenodo.25047984`](https://doi.org/10.5281/zenodo.25047984) | Three rounds (`N = 64/128`, extended to `T = 8,192`) finding no robust positive Lyapunov exponent near coupling onset `g ≤ 1.15`, tracing seed 4's positive verdict to its initial segment, and deferring `N = 2048`. Includes blind readability review and a CRLF line-ending hash correction. |

## Release Artifacts / 发行包与校验

[Current downloads and planned changes to historical file access / 当前下载与历史文件访问调整计划](docs/archive-migration.md)

Large archival bundles are published on **Zenodo** (per-case Option B records aggregated in the [**AgentResearchTrails** Zenodo Community](https://zenodo.org/communities/agentresearchtrails)), alongside the unified **`v1.0.1`** session-log archive and cross-case manifest on **GitHub Releases** (outside git history):

### Zenodo Community & Per-Case DOI Datasets (`v1.0.1`)

- **Zenodo Community**: https://zenodo.org/communities/agentresearchtrails (CC BY 4.0; authored verification scripts and Lean 4 code also reusable under MIT)

| Case | Concept DOI (All Versions) | `v1.0.1` Record & DOI | Session-Log ZIP (`agentresearchtrails-<case>-logs-v1.0.1.zip`) | Case-Material ZIP (`pbe`: `v1.0.1`; others: `2026-12-09`) |
|---|---|---|---|---|
| **PBE** | [`10.5281/zenodo.25047151`](https://doi.org/10.5281/zenodo.25047151) | [`10.5281/zenodo.25647934`](https://doi.org/10.5281/zenodo.25647934) (`25647934`) | `4,271,089` B · `5b16f37409f78e3207b9bb71ce5d3ad5887174fe088fe6795056e2dbb7744a49` | `424,360,122` B · `8f8c0cd1c80350471e1377b1f4e4e41bf55ba1fb75967d8899cfc16046f8879e` |
| **PN4** | [`10.5281/zenodo.25047013`](https://doi.org/10.5281/zenodo.25047013) | [`10.5281/zenodo.25647860`](https://doi.org/10.5281/zenodo.25647860) (`25647860`) | `8,229,160` B · `9beec90bea7176c81f6163601f14a06f612f97391d1cd217a3220188dc697654` | `91,474,024` B · `7c456df7d95bd5e758fdcbbc487186da82884ca29b8a03cd8a2630cecc10c4d5` |
| **C356** | [`10.5281/zenodo.25047871`](https://doi.org/10.5281/zenodo.25047871) | [`10.5281/zenodo.25647918`](https://doi.org/10.5281/zenodo.25647918) (`25647918`) | `2,731,030` B · `f0f98ce1869d727ced51fe55729eacc0fd8d4535dc2d71a091bb59ee0c3c1be4` | `236,048,175` B · `f16e07fe881727d78d61d825b6ce30972e93854f310c55aa10c48faa409ca4e6` |
| **RNN** | [`10.5281/zenodo.25047984`](https://doi.org/10.5281/zenodo.25047984) | [`10.5281/zenodo.25647924`](https://doi.org/10.5281/zenodo.25647924) (`25647924`) | `4,949,098` B · `c246e54655ed25737539d1b26978e0c5f02572dc886df0558de7ef7809c84e7c` | `257,062,968` B · `cdd052cb73d7c792d004fa917f7a05afadf6e29c040bb23826952d406518faea` |

*(Each Zenodo record also includes `.sha256` sidecars. PBE `v1.0.1` materials reassemble `PBE_round3_Windows_full_audited.zip.001`–`.005` to `419,736,463` bytes, SHA-256 `634a7db2f792c9dd0ab3f46e6e18db774a88aa20c1410ad5ac0a60d84754ea84`, replacing 4 reference PDFs with `references.json` while keeping all 20 proof and replay files byte-identical. PN4, C356, and RNN materials ZIPs are carried forward byte-for-byte unchanged from Zenodo `v1.0.0`, including the 2026-12-10 relative-link revisions in PN4 and RNN. Historical `v1.0.0` record IDs: PBE `25047152`, PN4 `25047014`, C356 `25047872`, RNN `25047985`.)*

### Unified GitHub Release (`v1.0.1`)

- **Release [`v1.0.1`](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/v1.0.1)**:
  - `research-session-logs-public-v1.0.1.zip` (`20,161,357` bytes, 77 sessions: 12 main + 65 sub-sessions; 38,891 logical events; 61,572 raw records; 77/77 JSONLs byte-identical to the four Zenodo `v1.0.1` split log ZIPs)
    - SHA-256: `45b8da539355e7cae9e5c9966b0ec87faf875e1828e5e2b9184bcf8d2b6e94b5`
    - Direct download: https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/research-session-logs-public-v1.0.1.zip
  - `research-session-logs-public-v1.0.1.zip.sha256`, `CHANGELOG-v1.0.1.md`, and `ARCHIVE-MANIFEST-v1.0.1.json` (pinning all four Zenodo per-case material bundles; GitHub Release `v1.0.1` does not bundle a separate ~1 GB combined materials ZIP).

## Reproducing the Static Site Build / 静态导出复现

> To reproduce a published site bundle, first check out the matching Git tag (for example, `git switch --detach site-v1.4.0`) and follow the build instructions at that revision. The `main` branch may contain unpublished changes.
>
> 复现已发布的站点包时，请先检出对应的 Git 标签（例如 `git switch --detach site-v1.4.0`），再按该版本的说明构建。`main` 分支可能包含尚未发布的改动。

### Rebuild from the public ZIP / 从公开日志一键重建

Run from the repository root with Python 3.11+, Git, Node 22.23.5 and npm 12.0.2. Download the [unified v1.0.1 log ZIP](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/research-session-logs-public-v1.0.1.zip) and provide a local clone of [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer) containing the pinned commit.

```bash
python3 tools/build_site.py \
  --logs ./research-session-logs-public-v1.0.1.zip \
  --exporter ../session-analyzer --out ./build/release --check-pinned
```

### Package an existing export / 单独打包已有站点

With a complete `dist/` tree, only Python 3.11+ and its standard library are required.

```bash
python3 tools/package_site_bundle.py --dist ./dist --out ./build/repack --check-pinned
```

Each command writes `AgentResearchTrails-dist.zip` and `AgentResearchTrails-dist.zip.sha256` to a **new** directory after verification. Use `--check-pinned` to match the deployment workflow's tag and ZIP digest. Omit it to build a local candidate for review. See [build requirements and checks](docs/reproducing-site.md) for storage, offline use and troubleshooting.

两条命令共用打包与解包校验逻辑。第一条使用所检出版本的注释、译文和会话标题，在临时目录构建查看器。第二条直接校验并打包已有的 `dist/`。输出目录须尚不存在。保留 `--check-pinned` 可核对部署配置中的标签和整包 SHA-256，去掉该参数可生成本地候选包。两者均不会改写部署配置、发布或部署。

### Manual export steps / 手动导出步骤

1. Unpack `research-session-logs-public-v1.0.1.zip` locally (for example into `./logs`, yielding `./logs/research-session-logs-public-v1.0.1/codex-home`).
2. Split into `{pbe,pn4,c356,rnn}` using this repository's `./overlay`:
   ```bash
   python3 tools/split_case_sites.py \
     --codex-home ./logs/research-session-logs-public-v1.0.1/codex-home \
     --overlay ./overlay \
     --cases ./overlay/cases.json \
     --out ./build/case-sites
   ```
   *(When reproducing the historical `v1.0.0` Zenodo session-log ZIPs via `tools/package_zenodo_split.py`, `overlay/sessions.json` is automatically excluded and the frozen `v1.0.0` `annotations.json` / `translations.json` snapshots under `overlay/v1.0.0/` are filtered per case so the generated `v1.0.0` ZIPs preserve their historical SHA-256 digests.)*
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
- **Citation**: See [`CITATION.cff`](CITATION.cff) or cite the corresponding Zenodo Concept / `v1.0.1` DOI above.
- **Open Content Attribution / 开放许可署名**: Third-party material retains its original licenses (see `ATTRIBUTION.md` at the root of the unified and per-case `v1.0.1` log ZIPs), including `openquantumproblems.com` (*Open Problems in Quantum Mechanics for AI Agents*, J.-P. Bruneton and contributors, CC BY 4.0), `pedersor/DFT_exconditions` (Apache 2.0), `arXiv:2611.13329v1` / GSCDB / Google Cloud documentation (CC BY 4.0), and `davidclark1/rnn-lyapunov` (MIT).

## Manual Cloudflare deployment / 手动部署

The **Deploy verified website** workflow runs only on manual dispatch from
`main`. It uses the prebuilt `site-v1.4.0` release. No build, push or PR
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
   The `v1.0.1` research archive stays separate.

默认只做预检。生产部署前请在 GitHub 的 production 环境设置分支限制及审批规则。
如果未设置审批，选择 production 后可能直接上线。线上检查失败不会自动回滚。

如需单独验收线上版本，请新建一次 `verify-only` 运行。它会校验发布包并比对两个域名共 26 个公开资源及自定义 HTTP 404 页面，无需 Cloudflare 凭证。若上传成功但验收失败，请勿直接重跑生产部署任务。
