# PN4 · Windows replay of the public archive, 14 December 2026

**Project-reported result · PASS.** The project rebuilt the PN4 proof from [Zenodo v1.0.0](https://doi.org/10.5281/zenodo.25047014) in a fresh directory on the original Windows machine. Both shipped scripts ran unchanged, with no resume and no reuse of prior PN4 objects or receipts. The nine third-party dependencies were checked and copied to an isolated directory.

[Download the Windows replay evidence](PN4-Windows-replay-2026-12-14.zip) (12,385 bytes) · [SHA-256 file](PN4-Windows-replay-2026-12-14.zip.sha256) · [Licensing and attribution](LICENSE.md)

## How to inspect the evidence

Verify the ZIP against the adjacent checksum before extracting it. Its SHA-256 is `4760638fecec764218f7f36b1f0685bb404b54273bdb2cfcb1ca5e9182836ab8`. Inside the extracted directory, `SHA256SUMS.txt` covers the other 17 files.

- Start with `Declarations.log` for the ten types and axiom lists. The corresponding Lean queries are in `Declarations.lean`.
- Read `TopAudit.log` alongside `TopAudit.lean` for the expanded bound and equality conditions. See `RootRecheck.log` for the root replay and `full.exit` and `verify.exit` for the two stage exits.
- Use `summary.json` to check coverage, tool versions and the original and distributed file digests. The commands and working directories in three measurement files (`MergedAll.json`, `TopAudit.json` and `RootRecheck.json`) use path placeholders. The mathematical output retains its original bytes.

The [historical receipt](../tree-crosscheck.json) supplies the comparison values below. The separate [GitHub Actions check](https://github.com/Yijia-Zhou/AgentResearchTrails/actions/runs/49116129438) covers archive structure only. See [Reproducing the PN4 checks](../../REPRODUCE.md) for the full build instructions.

## Run and coverage

The run began at 00:03:57 and finished at 06:18:56 on 14 December 2026 (UTC+08:00). The reported elapsed time was 6 h 14 min 59.517 s across both stages.

| Stage | Exit code | Scope |
|---|---:|---|
| `ReplayFull.ps1 -Stage Full` | 0 | Arithmetic and mathematical modules, numerical batches, generated tree and root |
| `VerifyRoot.ps1` | 0 | Expanded statement audit and stock `leanchecker --verbose MergedAll` replay of the root against its imports |

The full build covered 12 arithmetic modules, 205 mathematical modules and 60 mathematical audit declarations. It regenerated all 821 tree sources byte for byte and covered 12,149 packed subtrees. Default tree group size was 32.

| Quantity | Reported count | Comparison with the archived receipt |
|---|---:|---|
| Weights | 262,144 in 128 batches | Matches |
| Strict leaves | 5,387,228 in 2,631 batches | Matches |
| Domain exclusions | 1,131,134 in 553 batches | Matches |
| Cap leaves | 66,268 | Matches |
| All terminal leaves | 6,584,630 | Sum of the three categories |

## Digest comparison

The report records a 91,474,024-byte materials ZIP and unchanged inputs after the build. The first digest below matches the [public checker](../../check_pn4_public.py). The other two match `root_sha256` and `recorded_olean_sha256` in the historical receipt.

| Object | Reported SHA-256 |
|---|---|
| Public materials ZIP | `7c456df7d95bd5e758fdcbbc487186da82884ca29b8a03cd8a2630cecc10c4d5` |
| Generated root source | `7051735e4e8c064fecd8a31a85feb9cf8ec11c59d3711b4f5ad6e53362d55abe` |
| Rebuilt `MergedAll.olean` | `7f84a6b9a9b116294ace3898e226117ec8dfc583b10c3619c49a31d7cd0d1abe` |

The rebuilt object digest agrees with `MergedAll-checked.json`, `TopAudit.json` and `RootRecheck.json`. This comparison concerns one machine and the toolchain below. Cross-platform byte reproducibility remains untested.

## Declaration audit

`Declarations.log` lists the same three axioms for each of the following ten declarations — `propext`, `Classical.choice` and `Quot.sound`.

- Under `PN4.Archive.MergedAll` — `safe`, `original`, `global_bound`, `equality_iff`, `equality_count`, `rank_two_strict`.
- `PN4.reference_attains`.
- Under `PN4.FinalAudit` — `lower_bound`, `equality`, `count`.

The supplemental module `Declarations.lean` imported the fresh build to supply explicit `#check` output for `safe` and `original`. It exited successfully. The [declaration map](../../FORMALIZATION.md) explains the mathematical scope. The report counts 213 deprecation and style warnings and no unresolved errors.

## Environment

Windows x64, PowerShell 7.6.11, Python 3.9.13, pywin32 302 and Git 2.43.0.windows.1. Lean 4.37.0-rc1 at `0b77e12952ad39077d80d8bd6b66d601f225c321` and mathlib at `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`. The peak job commit charge reported for this run was 8.43 GiB.
