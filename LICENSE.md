# Licensing and Attribution / 许可与署名说明

Unless noted otherwise below, repository materials in `Yijia-Zhou/AgentResearchTrails` are distributed under the following terms:

## 1. Documentation, Website Copy, and Publisher Overlays — CC BY 4.0

Repository documentation (`README.md`, `docs/`, `verification/pn4/*.md`), static landing/agent surfaces (`site-root/index.html`, `site-root/llms.txt`, `site-root/404.html`), and publisher overlays (`overlay/`) are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

This aligns with the four archival datasets published in the [AgentResearchTrails Zenodo Community](https://zenodo.org/communities/agentresearchtrails):

- PBE: [`10.5281/zenodo.25047151`](https://doi.org/10.5281/zenodo.25047151) (`v1.0.0`: `25047152`)
- PN4: [`10.5281/zenodo.25047013`](https://doi.org/10.5281/zenodo.25047013) (`v1.0.0`: `25047014`)
- C356: [`10.5281/zenodo.25047871`](https://doi.org/10.5281/zenodo.25047871) (`v1.0.0`: `25047872`)
- RNN: [`10.5281/zenodo.25047984`](https://doi.org/10.5281/zenodo.25047984) (`v1.0.0`: `25047985`)

When reusing CC BY 4.0 materials, please credit the author (`Yijia Zhou`), link to the repository or relevant Zenodo DOI and license, and indicate any changes.

## 2. Repository Scripts, Checkers, and Tests — MIT License

Repository-authored code, packaging scripts, verification checkers, and tests under `tools/`, `tests/`, and `verification/pn4/check_pn4_public.py` are licensed under the [MIT License](LICENSE-MIT).

The standalone offline exercise in [`release-prep/`](release-prep/) carries its own [MIT License](release-prep/LICENSE).

## 3. Dedicated Subdirectory Notices

- [`verification/pn4/receipts/windows-replay-2026-12-14/`](verification/pn4/receipts/windows-replay-2026-12-14/LICENSE.md) — Dedicated licensing and attribution notice for the 14 December 2026 PN4 Windows replay evidence (CC BY 4.0 for report/receipts; MIT for `Declarations.lean`).

## 4. Third-Party Content and Tooling

- **Open Quantum Problems**: Problem pages, research notes, and PDF excerpts from *Open Problems in Quantum Mechanics for AI Agents* (J.-P. Bruneton and contributors, <https://openquantumproblems.com/>) referenced or included inside archived session logs are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Static Viewer (`session-analyzer`)**: The deployed static viewer exported by [`Yijia-Zhou/session-analyzer`](https://github.com/Yijia-Zhou/session-analyzer) and its bundled frontend libraries (Highlight.js, KaTeX) retain their respective upstream licenses; see [`site-root/viewer-notices.txt`](site-root/viewer-notices.txt).
