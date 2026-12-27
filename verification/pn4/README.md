# PN4 · The exact entropy minimum for six bases in dimension five

[Read the proof guide](PROOF.md) · [Inspect Lean statements](FORMALIZATION.md) · [Reproduce the checks](REPRODUCE.md) · [Public archive errata](ERRATA.md)

[![PN4 certificate structure](https://github.com/Yijia-Zhou/AgentResearchTrails/actions/workflows/verify-pn4.yml/badge.svg?branch=main)](https://github.com/Yijia-Zhou/AgentResearchTrails/actions/workflows/verify-pn4.yml)

For the six bases fixed in [PN4](https://openquantumproblems.com/np/PN4), the minimum over all density matrices is

$$V_5=6+5h_2((5+\sqrt5)/10)\approx 10.2524481255\ \mathrm{bits}.$$

Exactly 300 pure states attain it. In the specified phase convention they are the projectors onto $(b_j-\omega^\ell b_k)/\sqrt2$, where the columns come from the same basis, $j<k$, $\ell=0,\ldots,4$ and $\omega=e^{2\pi i/5}$. All mixed states give strict inequality.

## Where to start

- **Review the mathematics.** The [proof guide](PROOF.md) explains why strict concavity removes mixed states, why zeros in the probability vector matter, and how the certificate covers a continuum.
- **Review the formal claim.** Compare [Statement.lean](https://github.com/Yijia-Zhou/AgentResearchProofs/blob/2559f598532847fde743230a9c1dd645290b4483d69fb7ed7b7887ba71a9e80c/pn4/pn4_lean/PN4/Statement.lean#L18-L40) and [MergedAll.lean](https://github.com/Yijia-Zhou/AgentResearchProofs/blob/2559f598532847fde743230a9c1dd645290b4483d69fb7ed7b7887ba71a9e80c/pn4/generated-tree/MergedAll.lean#L263-L269) using the [declaration map](FORMALIZATION.md). Inspect [TopAudit.lean](https://github.com/Yijia-Zhou/AgentResearchProofs/blob/2559f598532847fde743230a9c1dd645290b4483d69fb7ed7b7887ba71a9e80c/pn4/audit/TopAudit.lean), [all ten axiom reports](https://github.com/Yijia-Zhou/AgentResearchProofs/blob/2559f598532847fde743230a9c1dd645290b4483d69fb7ed7b7887ba71a9e80c/pn4/replay-2026-12-14/Declarations.log) and the [root replay log](https://github.com/Yijia-Zhou/AgentResearchProofs/blob/2559f598532847fde743230a9c1dd645290b4483d69fb7ed7b7887ba71a9e80c/pn4/replay-2026-12-14/RootRecheck.log) online.
- **Check the distributed files.** Download the [materials ZIP](https://zenodo.org/records/25647860/files/agentresearchtrails-pn4-materials-2026-12-09.zip?download=1) from [Zenodo v1.0.1](https://doi.org/10.5281/zenodo.25647860) (materials ZIP byte-identical to historical `v1.0.0` `25047014`). Run the following from this directory with Python 3.9+.

```sh
python check_pn4_public.py agentresearchtrails-pn4-materials-2026-12-09.zip --expect receipts/tree-crosscheck.json
```

The badge covers this structural check. It compares tree data and archived receipts. It does **not** evaluate the leaf inequalities or build Lean. The [Windows instructions](REPRODUCE.md) describe those additional steps. The [14 December Windows replay report](receipts/windows-replay-2026-12-14/REPLAY.md) records a successful full build from the public ZIP and a matching root object digest.

## Provenance and scope

This investigation began on 1 December 2026 with the dimension-five results in the [27 November revision of the Open Quantum Problems ququart note](https://github.com/jpbruneton/open_quantum_problems/blob/9c62ab05dca2c0527a3d046e90246c809c647191/research/entries/complete-mub-entropy-ququart/manuscript/complete-mub-entropy-ququart.tex#L518-L578), research led by Jean-Philippe Bruneton. The initial sessions [reproduced the 10.2205-bit lower bound](https://github.com/Yijia-Zhou/AgentResearchTrails/blob/0267a233b8fd05c1843e957c9fdb5d1522fa71c7/overlay/translations.json#L3798), used the two-component theorem as a starting point and [applied Proposition 6 to 30 boxes](https://github.com/Yijia-Zhou/AgentResearchTrails/blob/0267a233b8fd05c1843e957c9fdb5d1522fa71c7/overlay/translations.json#L4390) in the three-component study. The final Lean proof derives the PN4 result from the specified measurements without assuming those earlier results.

The original Windows verification is dated 4 December. The [Open Quantum Problems proof of the global minimum](https://github.com/jpbruneton/open_quantum_problems/blob/47809ff9209d5e6f0ffdbee518010dfc02c849cd/research/entries/six-mub-entropy-ququint/manuscript/six-mub-entropy-ququint.tex) appeared on 7 December, and this project's Zenodo record appeared on 10 December. These dates distinguish internal milestones from public release. We make no publication-priority claim.

The two investigations obtained matching values and minimizers using separate certificates. This supplement addresses only the AgentResearchTrails proof. The Lean statements fix the six bases in the question. Classification of arbitrary complete sets up to equivalence is outside their scope.

GPT-6.2 Astra and Codex played leading roles in the mathematical reasoning, computation and Lean development. AI also assisted with these guides and the checker. The [research trail](https://agentresearchtrails.org/pn4/) documents the available sessions. The original global certificate generation took place in a separate cloud session outside those logs. The mathematical archive can be checked without the session logs.

For a stable reference, cite the DOI above and use a commit permalink for this supplement.
