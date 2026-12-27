# Reading the Lean proof

All paths on this page are inside `PN4_Lean4_verified_7051735e4e8c.zip` in the [Zenodo v1.0.1 materials](https://doi.org/10.5281/zenodo.25647860). The [replay guide](REPRODUCE.md) explains how to locate this archive.

## Check the meaning before the proof

Start with `pn4_lean/PN4/Statement.lean`. The scalar types matter. `I5` is `Fin 5`, `Vec` is a complex five-vector and `Mat` is a five-by-five complex matrix. `none` selects the computational basis. `some a` selects the column with exponent $(ax^2+kx)\bmod 5$ divided into a fifth-root phase and normalized by $\sqrt5$. The density condition contains only positive semidefiniteness and trace one. The measurement is the real part of a Hermitian quadratic form. The entropy summand uses the natural logarithm divided by $\ln 2$, with value zero at zero.

The membership test in `family` uses the matrix $cc^*$, so different global phases do not produce extra states. The count is the cardinality of the set of minimizing density matrices. To see the hypotheses expanded, read `audit/TopAudit.lean` alongside `audit/TopAudit.log`.

## Start at the root

In `generated-tree/MergedAll.lean` the namespace is `PN4.Archive.MergedAll`. Skip the large generated term for `safe` on a first pass. The first three results below `original` are its projections. The rank statement follows separately by applying `strict_of_rank_ge_two` to the global bound.

| Declaration | Meaning |
|---|---|
| `safe` | The concrete root box satisfies `BoxSafe`. |
| `original` | `GlobalBound ∧ EqualityClassification ∧ EqualityCount`, obtained by applying `PN4.safe_global` to `safe`. |
| `global_bound` | Every density matrix has entropy sum at least $V_5$. |
| `equality_iff` | A density matrix attains $V_5$ exactly when it belongs to `family`. |
| `equality_count` | The minimizing set has cardinality 300. |
| `rank_two_strict` | Rank at least two implies strict inequality. |

The explicit witness is `PN4.reference_attains` in `pn4_lean/PN4/Rank.lean`. The independent restatements `PN4.FinalAudit.lower_bound`, `equality` and `count` live in the audit module.

## Trace the dependencies

The following files are under `pn4_lean/PN4/`. The [mathematical guide](PROOF.md) explains the estimates.

| Review question | File and declaration |
|---|---|
| Why do the labels count distinct minima? | `EqualityFamily.lean` · `all_family_attain`, `state_injective`, `family_card` |
| Why are pure states sufficient? | `Mixed.lean` · `globalBound_iff_pure`, `pure_of_minimizer` |
| What remains after the analytic bound? | `Chart.lean` · `highMinimum_strict` and `Reduction.lean` · `reduction` |
| Does the chosen domain cover those states? | `ChartReduction.lean` · `chartRepresentative` and `CertificateEligible.lean` · `eligible_of_chart` |
| What happens at zero amplitudes? | `Local.lean` · `taylor_on_segment` and `Chart.lean` · `chart_taylor` |
| What handles equality? | `Caps.lean` · `closed_cap`, `closed_cap_equality` and `CapLeaf.lean` · `capLeaf_strict` |
| Which tests justify strict and excluded leaves? | `EqualityChecker.lean` · `strictCheck_sound` and `CertificateDomainIntSound.lean` · `fast_packed_excludes` |
| Where is packed arithmetic justified? | `CrossLeafBatchSound.lean` · `runBatch_safe` and `CrossLeafModelBankSound.lean` · `checkModel_safe` |
| Where does coverage become the original claim? | `KeyScan.lean` · `cover` and `Global.lean` · `safe_global` |

## Trust and limits

Search, encoding and scheduling can happen externally. The intended proof path requires proof terms whose types express the actual closed checks. For instance, `Eq.refl true` can inhabit a proposed type `check input = true` only when Lean can establish the required definitional equality. Inspect the drivers in `pn4_lean/tools/kernel_frames` and `kernel_domain`. A broken generator may fail, choose the wrong statement or produce unreliable files. Review both the target statement and the integrity of the build environment. Hashes alone cannot establish an inequality.

The archived `audit/final-root.log` and `audit/TopAudit.log` list only `propext`, `Classical.choice` and `Quot.sound` for the main claims. The logs contain no extra numerical oracle in the reported axiom lists. Reading them does not authenticate compiled dependencies. `leanchecker --verbose MergedAll` replays the root module against its imports. A clean full replay also rebuilds the generated prerequisite proofs with the pinned dependencies.

The project does not formalize the classification of all complete sets of bases, establish publication priority or assess the separate Open Quantum Problems proof.
