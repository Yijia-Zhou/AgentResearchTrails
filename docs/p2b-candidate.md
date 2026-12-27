# v1.0.1 private review build · 26 December 2026

P2-B ended at local verification. The [six candidate hashes](p2b-candidates.sha256) identify review inputs. At that stage the releases, DOI records, citation guidance, website and deployment pins remained unchanged. No ZIPs or private source logs are committed here.

## Replaying the historical build / 重演历史构建

The commands below require authorized copies of both original archives. Check their SHA-256 digests against the table before starting. See [current downloads and historical file access](archive-migration.md). To [rebuild the published site](reproducing-site.md), use the revised unified ZIP as the only log input.

本页记录 12 月 26 日的候选版复核。执行下列命令前，请准备两份获准使用的原始归档，并按下表核对 SHA-256。详见[当前下载与历史文件访问](archive-migration.md)。[重建已发布的站点](reproducing-site.md)所需的日志均来自修订版统一包。

| Historical input / 历史输入 | SHA-256 |
|---|---|
| `research-session-logs-public-2026-12-06.zip` | `aba7987963acdeec88b6aaaee407637ac09aab75607b792e3ab41bba6435b5a6` |
| `agentresearchtrails-pbe-materials-2026-12-09.zip` | `80723d2fcfc9282bf69bb01ed77584d4e50b788078403ad836b9c211d3827ba9` |

Use a clean checkout of this revision with Python 3.12.16 and zlib 1.4 for byte comparisons. Inputs must be the original v1.0.0 unified **logs** archive, the original Zenodo **PBE materials** ZIP and a copy of [local_condition_checks.py](https://github.com/pedersor/DFT_exconditions/blob/b2fdb79d3c6ca593f75c78dbace0af2eb42b3774/dft_exconditions/local_condition_checks.py). The same file is in the joined PBE archive as `materials/sources/PB_local_condition_checks.py`. The scripts check the inputs against fixed SHA-256 values and never execute the downloaded Python source. Use an empty output directory.

```sh
python -I -B tools/package_logs_v101.py \
  --input ../research-session-logs-public-2026-12-06.zip \
  --pb-source ../PB_local_condition_checks.py --out ../review
python -I -B tools/build_pbe_v101.py \
  ../agentresearchtrails-pbe-materials-2026-12-09.zip --out ../review
(cd ../review && sha256sum -c ../AgentResearchTrails/docs/p2b-candidates.sha256)
python -B -X utf8 -m unittest discover -s tests
```

The checksum command assumes this checkout is named `AgentResearchTrails`. All packages have an internal manifest excluding itself. Verify the external digests before unpacking or running bundled checks.

## Log scope

The starting point is the masked archive published as v1.0.0. The scripts require neither unmasked logs nor a private mapping. The [historical audit](sanitization-audit-v1.0.0.md) remains a record of v1.0.0. The new per-package `sanitize_report.json` records the delta only. For historical actions consult the original report. Each ZIP includes its own session index and the applicable credit notices.

* [changes.json](../tools/logs_v101/changes.json) uses one-based JSONL lines and zero-based indices, with `@` for one layer of decoded JSON. Half-open edit ranges refer to Unicode code points in the **v1.0.0 public leaf**, before any edits. Tool-truncated strings that are no longer valid JSON remain strings. The ledger records 147 inspected fields including unchanged decisions. 124 changed fields span 108 rows of 30 sessions. All 61,572 records stay in order.
* 18 affected boundaries across 14 fields recover 39 reference IDs using only the title, existing URL or placeholder, and reference from the recorded source row. This includes 35 public URL occurrences, three masked URLs and one error. No private mapping is consulted. A multi-line title and blank PDF titles are preserved as recorded. Original tool truncation outside these intervals remains.
* Two local searches, each with two copies, are reconstructed by line ranges and match markers from the pinned Apache-2.0 source. In `01-02` the PDF excerpts at lines 172 and 173 are handled independently, retaining the tool warning at 173. The two representations were different before redaction. This is a case-specific correction. The general ReleasePrep contract remains open in [#17](https://github.com/Yijia-Zhou/AgentResearchTrails/issues/17).
* The 201 review positions represent 146 groups. These counts use different units from the missing references. The decision ledger lists 45 retained excerpts and 156 omitted bodies or fragments. These are editorial decisions about these particular records. Neither host membership nor a length threshold establishes a license.

| Review family | Positions | Kept | Omitted |
|---|---:|---:|---:|
| G · joined result boundaries | 17 | 0 | 17 |
| H · other web or PDF extracts | 38 | 14 | 24 |
| E · escaped or partial strings | 32 | 0 | 32 |
| F · filtered results | 8 | 0 | 8 |
| L · unanchored line extracts | 4 | 0 | 4 |
| M · divergent command copy | 1 | 0 | 1 |
| W · historical host exceptions | 81 | 13 | 68 |
| A · article or mirror | 20 | 18 | 2 |

Retained groups are the direct arXiv 2611.13329v1 excerpts (18), Open Quantum Problems (9), GSCDB documentation and license (3), Google Cloud prose (5) and Clark README excerpts (10). Each relevant archive supplies the attribution and applicable license text or link. Mixed pages, uncertain sources and the NC-ND article in the review set receive no full-text restoration. Fragments without a reliable source boundary remain unassigned. The archive does not claim an exhaustive rights clearance.

### Version boundary and smoke check

The legacy [splitter](../tools/package_zenodo_split.py) continues to reproduce the four v1.0.0 log digests with 38 translations and no session-title overlay. For v1.0.1, freeze all four overlay files by LF-normalized SHA-256 at [9891fe5](https://github.com/Yijia-Zhou/AgentResearchTrails/tree/9891fe57f5a3567a3cda6a83027b395694df1a57/overlay). Use `--overlay` pointing at that snapshot if the working tree advances. The updated splitter scopes the case lists, annotations, title entries and translation occurrences to the packaged sessions.

Use the [pinned exporter setup](reproducing-site.md) with this revision's reviewed overlay and local npm cache. The smoke script stages the **actual four ZIPs** and compares them to the overlay in this checkout. It checks the original events and rendered permalink targets. It runs English, without Raw, using reserved `.invalid` download URLs. Temporary exports have no deployable version.

```sh
python -B tools/smoke_candidate.py --packages ../review --exporter ../session-analyzer --offline --jobs 4
```

Require 77 titles, 34 annotations (including two commands) and 469 translations covering 520 events. The translation hashes are computed from the source messages. Annotations have event IDs and no separate source hash. Compare their type, content and resolved targets.

The [review receipt](p2b-smoke.json) records the smoke results and independent ZIP checks. The only preview warning concerned an existing patch in `03-01-A02` at line 802. The viewer elided 3,406 lines from that preview. The source row matched v1.0.0 byte for byte.

## Materials and downstream evidence

* PBE has four external bibliography entries in [references.json](../tools/pbe_v101/references.json). See the [public verification instructions](../tools/pbe_v101/edition.md). Keep `PBE_round3_Windows_full_audited.zip.001` through `.005` together. The first four parts are 90 MiB each, the last is 42,249,103 bytes. The joined ZIP is 419,736,463 bytes with SHA-256 `634a7db2f792c9dd0ab3f46e6e18db774a88aa20c1410ad5ac0a60d84754ea84`.
* The original 93 fingerprints remain intact. The public inventory maps 82 unchanged files, seven pre-existing substitutions and four external references. The historical checks and archived transcripts retain their original scope.
* Use [AgentResearchProofs #1](https://github.com/Yijia-Zhou/AgentResearchProofs/pull/1) with `python -I scripts/check.py --pbe ../review/agentresearchtrails-pbe-materials-v1.0.1.zip --pbe-version v1.0.1`. Both editions must match the same 20 files. Archive comparison and rebuilding Lean have separate acceptance results.
* PN4, C356 and RNN retain their exact v1.0.0 materials ZIP bytes and filenames. Check against the [published table](../README.md) before reuse. Keep the old GitHub combined materials ZIP out of the candidate set.

## Subsequent gates

1. **P2-C** requires owner approval. Reserve actual new version IDs for the four records. Bind real download URLs and the reviewed log digests before computing final data versions or packaging the bilingual site with Raw. Recheck all overlays, citations, third-party notices, manifests and the rendered Raw copies. Skip the unused `site-v1.3.0` pin. Never deploy the smoke output.
2. **P2-D** requires publication approval. Update live links, both repositories' fixed download URLs and the explicit PBE version selector together. Run PN4 verification and trigger the Proofs archive job with a push containing `[check archives]` or a manual `workflow_dispatch`. Require a completed successful comparison against the new public records. An ordinary green PR with the archive job skipped does not satisfy this gate.
3. **P2-E** requires separate approval and a working replacement and rollback path. Review the old unified logs and materials, historical site downloads, Raw resources and caches, and old Zenodo record access together. Preserve historical tags, attribution and version provenance.
