# Current downloads and historical file access / 当前下载与历史文件访问

Use **v1.0.1** for the research archive and **site-v1.4.1** for the offline reader. The [revision notes](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/CHANGELOG-v1.0.1.md) cover corrected tool outputs, source attribution and third-party excerpts. PBE replaces four reference PDFs with bibliographic records and checksums. The mathematical conclusions, certificates and proof sources are unchanged.

研究归档请使用 **v1.0.1**，离线阅读请使用 **site-v1.4.1**。[修订说明](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/CHANGELOG-v1.0.1.md) 记录了工具输出、来源归属及第三方摘录的修订。PBE 材料以书目和校验记录替代四份参考 PDF。数学结论、证书和证明源码保持不变。

| Download / 下载 | Verification / 核验 |
|---|---|
| [Unified logs / 统一日志](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/research-session-logs-public-v1.0.1.zip) | [SHA-256](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/research-session-logs-public-v1.0.1.zip.sha256) |
| Case logs and materials / 分案日志与材料 · [PBE](https://zenodo.org/records/25647934) · [PN4](https://zenodo.org/records/25647860) · [C356](https://zenodo.org/records/25647918) · [RNN](https://zenodo.org/records/25647924) | [File URLs and hashes / 文件直链与摘要](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/ARCHIVE-MANIFEST-v1.0.1.json) |
| [Offline site / 离线站点 · `site-v1.4.1`](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/site-v1.4.1/AgentResearchTrails-dist.zip) | [SHA-256](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/site-v1.4.1/AgentResearchTrails-dist.zip.sha256) |
| [Site paired with the v1.0.1 manifest / v1.0.1 清单配套站点 · `site-v1.4.0`](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/site-v1.4.0/AgentResearchTrails-dist.zip) | [SHA-256](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/site-v1.4.0/AgentResearchTrails-dist.zip.sha256) |

The v1.0.1 manifest and the [27 December checks](archive-access-checks.json) refer to `site-v1.4.0`. In `site-v1.4.1`, only the homepage and root `llms.txt` change. Both versions contain identical files for all four cases.

v1.0.1 清单和 [12 月 27 日的核验回执](archive-access-checks.json)对应 `site-v1.4.0`。`site-v1.4.1` 仅更新首页和根目录的 `llms.txt`。两个版本的四案文件逐字节一致。

The four case downloads replace the combined materials ZIP. PN4, C356 and RNN retain their original materials bytes and dated filenames.

四案材料分别下载，取代原统一材料总包。PN4、C356 和 RNN 的材料包沿用原始字节和带日期的文件名。

## Read offline / 离线阅读

The case viewers load data over HTTP. Extract the site ZIP, then run this command from the folder containing `dist/` with Python 3. Open `http://127.0.0.1:8000/` in your browser. Press Ctrl+C in the terminal to stop the server.

案例查看器通过 HTTP 加载数据。解压站点 ZIP 后，在包含 `dist/` 的目录中用 Python 3 运行下方命令，再用浏览器打开 `http://127.0.0.1:8000/`。阅读结束后，在终端按 Ctrl+C 停止服务。

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

## Earlier editions / 历史版本

**Effective 27 December 2026 (UTC).** The four GitHub ZIPs below and their four checksum files were withdrawn. The files on all four Zenodo 1.0.0 records now require authorization. The release pages, Git tags, DOIs and record metadata remain public for citation. The [pre-migration snapshot](https://github.com/Yijia-Zhou/AgentResearchTrails/blob/edd89fc9994171919738b6395d98792ab8b4bf2d/docs/archive-migration.md) records the earlier public access check on 27 December.

**2026 年 12 月 27 日（UTC）生效。** 下表中的四份 GitHub ZIP 及四份校验文件均已撤下。四条 Zenodo 1.0.0 记录的文件访问已设为受限。原发布页、Git 标签、DOI 和记录元数据仍公开可查，供历史引用。12 月 27 日的[迁移前快照](https://github.com/Yijia-Zhou/AgentResearchTrails/blob/edd89fc9994171919738b6395d98792ab8b4bf2d/docs/archive-migration.md)记录了调整前的公开访问情况。

| Edition / 版本 | Historical ZIP / 历史文件 | SHA-256 |
|---|---|---|
| [v1.0.0](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/v1.0.0) | `research-session-logs-public-2026-12-06.zip` | `aba7987963acdeec88b6aaaee407637ac09aab75607b792e3ab41bba6435b5a6` |
| v1.0.0 | `case-materials-public-2026-12-09.zip` | `b6cfe63022e7f22ec20cbf24bd7e814656bce427d891148fd63d66b9d92e5159` |
| [site-v1.1.0](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/site-v1.1.0) | `AgentResearchTrails-dist.zip` | `5b7a07d070520aaead43c514bd6859d5d7c482ed439c13206897d8fdad73030a` |
| [site-v1.2.0](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/site-v1.2.0) | `AgentResearchTrails-dist.zip` | `515989ddae1b403272a9110f19f3a45f230ae1c9a1a244fda4305ed919a75e12` |

| Case / 案例 | 1.0.0 · Metadata / 历史元数据 | 1.0.1 · Public files / 公开文件 |
|---|---|---|
| PBE | [25047152](https://doi.org/10.5281/zenodo.25047152) | [25647934](https://doi.org/10.5281/zenodo.25647934) |
| PN4 | [25047014](https://doi.org/10.5281/zenodo.25047014) | [25647860](https://doi.org/10.5281/zenodo.25647860) |
| C356 | [25047872](https://doi.org/10.5281/zenodo.25047872) | [25647918](https://doi.org/10.5281/zenodo.25647918) |
| RNN | [25047985](https://doi.org/10.5281/zenodo.25047985) | [25647924](https://doi.org/10.5281/zenodo.25647924) |

## Reproducing earlier work / 复核与重建

The [historical audit](sanitization-audit-v1.0.0.md) requires an authorized copy of the original unified logs. Replaying the [revision process](p2b-candidate.md) also requires an authorized copy of the original Zenodo PBE materials ZIP and the pinned Python source. To [rebuild the published site](reproducing-site.md), use the public v1.0.1 unified logs and check out the tag for your ZIP (`site-v1.4.1` or `site-v1.4.0`).

复核[历史审计](sanitization-audit-v1.0.0.md)需要获准使用的原版统一日志。重演[修订过程](p2b-candidate.md)还需要获准使用的 Zenodo 原版 PBE 材料包和指定版本的 Python 源文件。[重建已发布的站点](reproducing-site.md)时，请使用公开的 v1.0.1 统一日志，并检出与所选 ZIP 对应的标签（`site-v1.4.1` 或 `site-v1.4.0`）。

## Public access checks / 公开访问核验

[Verification record (JSON) / 逐项核验回执](archive-access-checks.json) · [Live site / 线上站点](https://github.com/Yijia-Zhou/AgentResearchTrails/actions/runs/52080408855/job/161220254198) · [PN4 certificate / PN4 证书](https://github.com/Yijia-Zhou/AgentResearchTrails/actions/runs/52074596865/job/161163222124) · [Proof archives / 证明归档](https://github.com/Yijia-Zhou/AgentResearchProofs/actions/runs/52074587735/job/161163098492)

On 27 December 2026 (UTC), all eight old GitHub download links returned 404. All 16 historical Zenodo files required sign-in for web downloads and returned 403 through the content API. After retries, all six current GitHub files and all 16 current Zenodo files downloaded in full and matched their published SHA-256 digests.

2026 年 12 月 27 日（UTC）复核时，8 条旧 GitHub 下载链接均返回 404。匿名访问 16 个旧版 Zenodo 文件时，网页下载链接均跳转至登录页，文件内容 API 均返回 403。重试后，现行 GitHub 的 6 个文件和 Zenodo 的 16 个文件均完整下载，SHA-256 与已发布的摘要一致。

The live checks covered 145 paths on each public domain. All 36 retired paths led to the custom 404 page. The live sample included 1,832 Raw records and eight Agent Markdown blocks. A separate offline check matched all 61,572 Raw records in the site bundle to the revised logs.

两个公开域名各核验了 145 条路径，36 条已停用路径均指向站点的自定义 404 页面。线上抽查覆盖 1,832 条 Raw 记录和 8 个 Agent Markdown 分块。另行离线比对确认，站点包中的 61,572 条 Raw 记录均与修订版日志逐条一致。

These checks cover the public endpoints listed in the record. They leave private access grants, Worker preview URLs and aliases, other cache locations and prior downloads unverified.

核验仅覆盖回执所列的公开入口。个人访问授权、Worker 预览地址与别名、其他缓存节点及此前下载的副本均未核查。
