# Reproducing the site bundle

The [README](../README.md#reproducing-the-static-site-build--静态导出复现) gives both commands. Run them from the AgentResearchTrails repository root. Use a clean checkout of the revision you want to reproduce. Local edits to `overlay/`, `site-root/` or the [export configuration](../tools/site-export-config.json) change the inputs.

## Full build

1. Place the [unified v1.0.1 log ZIP](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/download/v1.0.1/research-session-logs-public-v1.0.1.zip) in the repository root. Keep it zipped. The builder checks its byte length and SHA-256 before extracting the session index and rollouts. The case-material ZIP and the four Zenodo downloads are unnecessary.
2. Use Python 3.11 or later with zlib, Git, Node 22.23.5 and npm 12.0.2. The builder checks the exact Node and npm versions. Allow roughly 6 GiB of spare disk space across the system temporary directory and the output filesystem. The latter holds the staged ZIP and a full verification copy of the site.
3. If you already have a local [session-analyzer](https://github.com/Yijia-Zhou/session-analyzer) clone containing [the configured commit](https://github.com/Yijia-Zhou/session-analyzer/commit/a9e2eaa44afe77a91d0ed6a27af597eaab492fe8), skip the clone command and pass that directory to `--exporter`.

```bash
git clone --branch v0.3.0-development https://github.com/Yijia-Zhou/session-analyzer.git ../session-analyzer
python3 tools/build_site.py \
  --logs ./research-session-logs-public-v1.0.1.zip \
  --exporter ../session-analyzer --check-pinned
```

The builder invokes [the case splitter](../tools/split_case_sites.py) with this repository's overlay. It uses `git archive` to take the exporter's build inputs from the configured commit. It runs `npm ci` and `npm run build` in the temporary snapshot, leaving your checkout and its installed dependencies alone. A first run normally needs access to the npm registry. With a populated cache, pass `--offline` to keep npm offline.

Exports run one at a time by default. Use `--jobs 2` through `--jobs 4` to trade memory for speed. Each case must match its configured `dataVersion`. The builder then copies the nine root files and runs the same packager used for standalone exports. Temporary logs, exports and the viewer build are discarded. To keep an editable `dist/` tree, follow the manual steps in the README.

## Standalone packaging

For a completed export, run the following from the same revision. This step uses the Python standard library.

```bash
python3 tools/package_site_bundle.py --dist ./dist --out ./build/repack --check-pinned
```

- The packager compares root files with `site-root/`, checks the configured viewer asset hashes in all four cases and verifies the case metadata, source links, data manifests, agent blocks and export report totals. It rejects extra files, links, path collisions, and files or totals beyond the deployment limits.
- It writes regular files in lexicographic order under `dist/`, with no directory entries. The configuration fixes the ZIP timestamp, Unix mode and DEFLATE level. Local paths, file modification times and permissions do not enter the archive.
- It writes a two-space, LF-terminated checksum file and runs [the deployment verifier](../tools/verify_site_bundle.py) in a fresh directory. Extraction checks CRCs. The packager compares every extracted path and file with the input before moving the pair into the destination.

## Interpreting the result

Both commands default to `--out ./build/release`. Choose a new directory outside the input tree on each run. Successful builds contain only `AgentResearchTrails-dist.zip` and `AgentResearchTrails-dist.zip.sha256`. All steps run locally. The scripts have no release or deployment step.

| Result | Meaning |
| --- | --- |
| `PIN MATCH` | The configured tag and the complete ZIP digest match the [deployment workflow](../.github/workflows/deploy-cloudflare.yml). This works before the corresponding release exists. |
| `CANDIDATE` | Without `--check-pinned`, all input and round-trip checks still run. The ZIP digest is available for review. |
| Failure | Check the first failing input, version, path or hash. The scripts leave any existing destination untouched and do not save a failed candidate. |

The Linux reference builds used Python 3.12.16 and zlib 1.3.

| Site tag | Files | Uncompressed bytes | ZIP bytes |
| --- | ---: | ---: | ---: |
| `site-v1.4.1` | 1,996 | 2,196,000,491 | 231,688,597 |
| `site-v1.4.0` | 1,996 | 2,195,998,303 | 231,687,636 |

To reproduce `site-v1.4.1` by repackaging, verify the [site-v1.4.0 ZIP](https://github.com/Yijia-Zhou/AgentResearchTrails/releases/tag/site-v1.4.0) against its [recorded digest](p2c-site-acceptance.json) and extract it into an empty directory. Replace only `dist/index.html` and `dist/llms.txt` with their counterparts from `site-root/` at the `site-v1.4.1` revision. Run the standalone packaging command above from that revision with `--dist` pointing to the extracted `dist/`. The result must match the full build from the v1.0.1 logs byte for byte.

Different compressor versions can produce different bytes. If the case versions match but the whole ZIP differs, compare the input file hashes, root line endings, ZIP settings and the Python/zlib versions printed by the packager.

## Reviewing an intentional change

Keep the workflow's reviewed digest separate from candidate generation. For a change confined to root pages, copy the new root files into a fresh export or run the full builder. For overlay or exporter changes, use the manual export steps first and review all four new `dataVersion` values. If the viewer changes, compare its shared files across the four exports and review changes to `viewerAssets` and the viewer notices. Record the reviewed inputs and ZIP settings in the configuration before building a candidate. The tools never update pins automatically.

A structural check cannot establish whether new material is safe to disclose. Review the content and exercise links and viewer navigation separately. To run the regression tests without downloading any logs or installing npm packages, use the following command.

```bash
python3 -X utf8 -m unittest discover -s tests -v
```
