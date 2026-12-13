# PN4 · The exact entropy minimum for six bases in dimension five

[Read the proof guide](PROOF.md) · [Inspect Lean statements](FORMALIZATION.md) · [Reproduce the checks](REPRODUCE.md) · [Public archive errata](ERRATA.md)

[![PN4 certificate structure](https://github.com/Yijia-Zhou/AgentResearchTrails/actions/workflows/verify-pn4.yml/badge.svg?branch=main)](https://github.com/Yijia-Zhou/AgentResearchTrails/actions/workflows/verify-pn4.yml)

For the six bases fixed in [PN4](https://openquantumproblems.com/np/PN4), the minimum over all density matrices is

$$V_5=6+5h_2((5+\sqrt5)/10)\approx 10.2524481255\ \mathrm{bits}.$$

Exactly 300 pure states attain it. In the specified phase convention they are the projectors onto $(b_j-\omega^\ell b_k)/\sqrt2$, where the columns come from the same basis, $j<k$, $\ell=0,\ldots,4$ and $\omega=e^{2\pi i/5}$. All mixed states give strict inequality.

## Where to start

- **Review the mathematics.** The [proof guide](PROOF.md) explains why strict concavity removes mixed states, why zeros in the probability vector matter, and how the certificate covers a continuum.
- **Review the formal claim.** Compare `Statement.lean` and `MergedAll.lean` using the [declaration map](FORMALIZATION.md). The archived Windows logs record a successful Lean run.
- **Check the distributed files.** Download the [materials ZIP](https://zenodo.org/records/25047014/files/agentresearchtrails-pn4-materials-2026-12-09.zip?download=1) from [Zenodo v1.0.0](https://doi.org/10.5281/zenodo.25047014). Run the following from this directory with Python 3.9+.

```sh
python check_pn4_public.py agentresearchtrails-pn4-materials-2026-12-09.zip --expect receipts/tree-crosscheck.json
```

The badge covers this structural check. It compares tree data and archived receipts. It does **not** evaluate the leaf inequalities or build Lean. The [Windows instructions](REPRODUCE.md) describe those additional steps. A fresh end-to-end build from the sanitized ZIP remains unconfirmed.

## Provenance and scope

The posted problem and its candidate value motivated this investigation. The project records a start on 1 December 2026 and an original Windows verification on 4 December. The [Open Quantum Problems note](https://openquantumproblems.com/research/six-mub-entropy-ququint.pdf?v=2026-12-07) appeared on 7 December. This project's Zenodo record appeared on 10 December. These dates distinguish internal milestones from public release. We make no publication-priority claim.

The two investigations obtained matching values and minimizers using separate certificates. This supplement addresses only the AgentResearchTrails proof. The Lean statements fix the six bases in the question. Classification of arbitrary complete sets up to equivalence is outside their scope.

GPT-6.2 Astra and Codex played leading roles in the mathematical reasoning, computation and Lean development. AI also assisted with these guides and the checker. The [research trail](https://agentresearchtrails.org/pn4/) documents the available sessions. The original global certificate generation took place in a separate cloud session outside those logs. The mathematical archive can be checked without the session logs.

For a stable reference, cite the DOI above and use a commit permalink for this supplement.
