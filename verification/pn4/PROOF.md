# Why the six entropy measurements have exactly 300 minimizers

This guide explains the main reductions in the [Zenodo v1.0.1 proof](https://doi.org/10.5281/zenodo.25647860) and where finite certificates enter. The materials ZIP is byte-identical to the one in v1.0.0 (record `25047014`). The Lean files supply the full estimates and finite computations. File names below refer to `pn4_lean/PN4/` inside the final proof ZIP unless otherwise indicated. The [declaration map](FORMALIZATION.md) gives the entry points for checking the formal statements.

## 1. The question and the result

Measure a state on a five-dimensional complex Hilbert space in six different orthonormal bases. Each measurement has its own distribution, and we add the six Shannon entropies. A state concentrated in one basis is uniform in the other five. That state therefore gives $5\log_2 5$ bits. A much better strategy turns out to be to put equal mass on two coordinates of one basis and choose a phase which cancels one amplitude in each remaining basis.

Use the computational basis and the columns of $D^a F_5$ for $a\in\mathbb F_5$, as specified in [PN4](https://openquantumproblems.com/np/PN4). With $\omega=\exp(2\pi i/5)$, the latter columns have entries

$$b_{ak}(x)=5^{-1/2}\omega^{ax^2+kx}.$$

Write $P_{bj}$ for the rank-one projector onto column $j$ of basis $b$. A density matrix is a positive semidefinite complex matrix of trace one. Put $p_{bj}=\mathrm{Tr}(\rho P_{bj})$ and

$$S(\rho)=\sum_{b,j}\eta(p_{bj}),\qquad \eta(p)=-p\log_2 p,\qquad \eta(0)=0.$$

Each of the six distributions has mass one, so the 30 probabilities sum to six.

**Theorem.** Let $h_2(q)=\eta(q)+\eta(1-q)$ and $q=(5+\sqrt5)/10$. For every such density matrix,

$$S(\rho)\ge V_5=6+5h_2(q).$$

Equality holds exactly at the projectors onto vectors

$$c=(b_j-\omega^\ell b_k)/\sqrt2,\qquad j<k,\quad \ell\in\mathbb F_5,$$

where the two columns are in the same one of the six specified bases. There are exactly 300 distinct minimizing matrices. In particular the inequality is strict at rank two and above.

The column phases here are fixed. Under a change of basis one can transport the projectors along with the measurements. Rephasing the individual columns without transporting the relative coefficients can change the written list of vectors. The Lean theorem avoids this ambiguity by defining every column explicitly in `Statement.lean`.

## 2. Attainment and counting

First take $c=(e_0-e_1)/\sqrt2$. In the computational basis the two nonzero probabilities are both $1/2$, giving one bit. In another basis the five probabilities are the values of

$$\frac{|1-\omega^r|^2}{10}=\frac{1-\cos(2\pi r/5)}5$$

as $r$ runs over the five residues. Indeed, evaluating a column at 0 and 1 gives phases differing by a linear function of its column index with nonzero slope. The choice of sign in the exponent permutes this list. There is one zero and there are two copies each of $(5+\sqrt5)/20$ and $(5-\sqrt5)/20$. Equivalently, they form two equal halves of a binary distribution with masses $q$ and $1-q$, plus the zero entry. The entropy is $1+h_2(q)$. Summing gives the claimed value.

The same probability pattern holds for every candidate, including those whose defining columns come from a quadratic-phase basis. The formal calculation in `Equality.lean` and `EqualityFamily.lean` uses exact arithmetic in the fifth cyclotomic field. For example, it replaces the fourth power of the primitive root by minus the sum of the first four powers starting at degree zero. This representation lets us decide exactly when the phases cancel and an amplitude vanishes.

We can recover the label from the projector. The defining basis is the unique one with just two nonzero readings. Their positions determine the unordered pair. Ordering it by $j<k$ removes the exchange ambiguity. In this basis the off-diagonal matrix entry of the projector then determines the relative phase. Global phase has already disappeared. Thus all $6\binom52\cdot5=300$ choices give distinct matrices. The formal implementation distinguishes the states via labelled measurement data in `state_injective`. The declarations `family_card` and `all_family_attain` give the cardinality and the entropy calculation separately.

We now know that every candidate attains the proposed value. It remains to prove strict inequality for every other state.

## 3. Removing mixed states and most of the interior

For a complete set of mutually unbiased bases the measurement probabilities reconstruct the state. One way to see this is to subtract $I/5$ from each projector. Within any one basis these traceless operators sum to zero and span a four-dimensional real space. Between bases their Hilbert–Schmidt products vanish because the squared overlaps are $1/5$. Together they span all 24 traceless Hermitian directions. The resulting reconstruction formula for a trace-one matrix is

$$\rho=\sum_{b,j}p_{bj}P_{bj}-I.$$

Taking the trace against any one measurement projector checks the formula directly. The same-basis term gives the desired probability and the five other bases each contribute $1/5$, canceling the identity term. See `Tomography.lean` for the formal reconstruction.

Different density matrices therefore differ in at least one distribution. Each distribution depends affinely on the state. Strict concavity of Shannon entropy on a probability simplex yields strict concavity of the sum on density matrices, including mixtures with zero probabilities. Applying this fact to a spectral decomposition proves two things. A bound for all pure states extends to all states. Once it is known, a nontrivial mixture of distinct pure states cannot attain it. `Mixed.lean` proves the reduction to pure states first and then uses the lower bound to characterize equality.

Taking the trace of the reconstruction formula against $\rho$ gives $\sum p_{bj}^2=1+\mathrm{Tr}(\rho^2)$. Thus for a pure state the first two power sums are 6 and 2. This makes it possible to discard a substantial part of the domain analytically.

Suppose every reading is at least $1/49$. On $[1/49,1]$ the following polynomial is a lower bound for entropy in natural units:

$$Q(x)=\frac{-251003x^2+180357x+4356}{100000}\le -x\ln x.$$

The choice of coefficients makes summation particularly useful. Substituting the power sums and the number of readings gives

$$\sum Q(p_{bj})=\frac{-251003\cdot2+180357\cdot6+4356\cdot30}{100000}=7.10816.$$

This exceeds $V_5\ln 2$, approximately $7.106456$. The strict comparison uses certified logarithmic bounds. Rounded decimal approximations only illustrate the size of the gap.

For the polynomial comparison, `CertificateAnalytic.lean` verifies rational lower estimates at the 97 points $i/98$ for $2\le i\le98$. The endpoint allowance is $7/100000$. Concavity puts the true entropy above its chord. The quadratic exceeds its own chord on one mesh interval by at most $2.51003/(4\cdot98^2)$, less than the allowance. The endpoint allowance therefore covers the interpolation error on every mesh interval.

Consequently, any remaining possible counterexample is a pure state outside the candidate set with some reading strictly below $1/49$. This is the reduction implemented in `Reduction.lean`. The case of equality at the cutoff was already covered by the polynomial argument.

## 4. An eight-dimensional closed box

A normalized vector in five complex dimensions has ten real components, one normalization constraint and one irrelevant overall phase. A convenient set of eight real coordinates comes from dividing by a nonzero component and setting the resulting first coordinate to one. This is a projective chart. Its use requires a justification that the chosen domain captures every remaining case.

The proof in `ChartReduction.lean` first moves a minimum reading to computational outcome 4, numbering from zero. Among the other computational entries it selects a pivot of largest modulus and moves it to index 0. The pivot cannot vanish since the state has unit mass. Additional symmetries put coordinates in specified sectors and orient the representative. The transformations preserve total entropy and membership in the candidate family. For the reduction, one such representative per state suffices.

Let $z_0=1$ and use real and imaginary parts of $z_1,\ldots,z_4$ in that order. Multiply them by $J=16384$. The root in `Certificate.lean` is the product of the following closed intervals in the scaled coordinates.

| Coordinate | Real interval | Imaginary interval |
|---|---|---|
| $z_1$ | $[0,16384]$ | $[0,10240]$ |
| $z_2$ | $[0,16384]$ | $[-10240,10240]$ |
| $z_3$ | $[-16384,16384]$ | $[-16384,16384]$ |
| $z_4$ | $[-4736,4736]$ | $[-4736,4736]$ |

Only the endpoints are encoded as integers. Each box contains all real points between them. A represented vector defines the state $zz^*/\|z\|^2$. Further conditions constrain the coordinate disks, the sectors, the small designated probability and its ordering relative to the other 29 outcomes. The implication from the actual chart construction to these necessary tests is `eligible_of_chart` in `CertificateEligible.lean`.

The assertion `BoxSafe` is conditional at the point level. It requires strict inequality for every eligible point of the box whose state lies outside the candidate family. It permits overlap between boxes, ineligible points and the previously classified candidates. The proof of coverage has to preserve precisely this assertion at each split.

## 5. Neighborhoods where equality is possible

Near a minimizer we bound the entropy gap in terms of the distance from the minimizing ray. For a unit candidate $c$ and a unit state vector $z$ put

$$t=1-|\langle c,z\rangle|^2.$$

For $0\le t\le 1/90$ the local theorem gives

$$\big(S(zz^*)-V_5\big)\ln 2\ge \frac{14}{100}t.$$

At $t=0$ the two unit vectors agree up to phase and give the same state. At every positive $t$ in the interval the right side is strictly positive, including at the outer boundary. This is exactly the distinction needed for `BoxSafe`.

To understand the estimate, fix the reference candidate and adjust the overall phase of $z$. For positive $t$ write $z=\sqrt{1-t}\,c+\sqrt t\,w$ with $w$ a unit vector orthogonal to $c$. For each measurement column $b_i$, let $p_i$ and $a_i$ be the corresponding probabilities at $c$ and $w$. Let $d_i$ be the real part of the product of the conjugated amplitude at $c$ and the amplitude at $w$. The exact probability change is

$$p_i(z)-p_i=2\sqrt{t(1-t)}\,d_i+t(a_i-p_i).$$

If $p_i=0$, the interference term is zero as well. The new probability is exactly $ta_i$. At a positive value this contributes $-ta_i\ln t-ta_i\ln a_i$ in natural units. At zero the contribution vanishes by continuity. This exact expression captures the entropy gained as a previously absent outcome acquires positive probability.

For the positive reference probabilities, the tangential first-order contribution cancels after summation. The proof bounds the logarithmic remainders and the quadratic terms together with the terms at the zero readings. Combining these estimates gives the uniform coefficient $14/100$ throughout the closed cap. The theorem `closed_reference_cap` in `LocalReference.lean` establishes this bound for the reference candidate. The symmetry argument in `Caps.lean` transports the result to every candidate.

Finally a leaf needs a bound that holds for all its points. `LocalCapInteger.lean` supplies the interval comparison for the squared overlap with a specified center. `CapLeaf.lean` combines this comparison with the local theorem. Boxes that cross a boundary can be subdivided until another test or a more precise enclosure applies. The existing certificate records the actual successful subdivisions.

## 6. A lower bound away from the candidates

The global calculation uses a homogeneous entropy gap. In the chart put $N=\|z\|^2$ and

$$F(z)=N\ln 2\,[S(zz^*/N)-V_5].$$

The pivot ensures $N\ge1$. Multiplication maintains the sign and lets us work with unnormalized squared amplitudes $r_i=|\langle b_i,z\rangle|^2$. Since $\sum_i r_i=6N$, expansion gives

$$F(z)=6N\ln N-\sum_i r_i\ln r_i-NV_5\ln 2.$$

The estimate in `Chart.lean`, `chart_taylor`, states that whenever $z_0=1$ and $u_0=0$,

$$F(z+u)\ge F(z)+D_uF(z)-13\|u\|^2.$$

The line segment stays in the chart. A measurement amplitude along that line is complex affine in the real segment parameter. If identically zero, it contributes zero. Otherwise it has at most one zero. Near a zero the entropy term behaves like a constant multiple of $-s^2\ln(s^2)$ plus a quadratic term, where $s$ measures displacement from the zero. The first derivative extends continuously, although a naive bound on the absolute second derivative need not hold. A one-sided lower estimate is sufficient. `Local.lean` proves the segment estimate through the finite exceptional set and includes the endpoints.

For intuition, let $m$ be a box center in unscaled real coordinates and $h_i$ the eight half-widths. Minimizing a linear form over this rectangle gives the negative sum of the products of absolute coefficients and half-widths. A sufficient strict test is therefore

$$F(m)-\sum_{i=1}^8|\partial_iF(m)|h_i-13\sum_{i=1}^8 h_i^2>0.$$

The implementation tracks approximation errors in the center value and the linear term to obtain a lower bound valid across the box. `WeightedTaylor.lean` accounts for the errors introduced by approximating the logarithmic weights. `EqualityChecker.lean` then turns a positive certified margin into a strict entropy inequality.

Some boxes are safe for a different reason. A disk or sector constraint may fail everywhere. The designated probability may be too large throughout, or a competing measurement may be provably smaller throughout. The integer domain checks in `CertificateDomainIntSound.lean` imply exclusion from the eligible set. When a test is inconclusive, the search can try another test or subdivide the box.

## 7. From finite arithmetic to a covering argument

The completed tree has three kinds of terminal boxes.

| Kind | Count | What the proof establishes |
|---|---:|---|
| Strict | 5,387,228 | A positive margin from the entropy lower estimate |
| Domain | 1,131,134 | No eligible representative in the box |
| Cap | 66,268 | Membership in a certified neighborhood with equality characterized |
| Total | 6,584,630 | All terminal boxes accounted for |

Strict boxes are processed in batches. The packed calculations use slots spaced 128 bits apart. Range bounds keep the arithmetic in each slot well defined. For example, the absolute value of the signed margin is less than $2^{95}$, so the 96-bit sign test agrees with the integer sign. The logarithmic table has $2^{18}$ weights, with calibration against rational lower and upper bounds. Together, the lemmas in `CrossLeafFinalBounds.lean`, `CrossModelCalibration.lean` and `CrossLeafModelBankSound.lean` connect the packed computation to the inequality for each individual box.

The next step is to match each certified box to its position in the tree. The checker encodes the sixteen endpoints by adding 16384 to each and using 16 bits per endpoint. The resulting 256-bit key specifies the box in the allowed range. When an internal node splits along an axis, the child intervals are closed and share the chosen midpoint. The proof of `half_key` in `KeyGeometry.lean` connects arithmetic on keys to this geometric operation.

A depth-first scan consumes keys from three checked streams. Each leaf must match the box reached by the splits. The scan must finish with no residual keys. The inductive argument in `KeyScan.lean` proves safety at a subtree root using the safety of its leaves. The upper merge layers use `split_safe` again. The closed children cover their shared faces. This matters for equality because even a single omitted boundary point could be an additional minimizer.

The companion Python check compares 12,149 packed subtrees and their joins to the certificate. The first eight levels correspond to 255 implicit splits, leaving 256 roots. The remaining forest has 6,584,630 leaves and 6,584,374 binary internal nodes. Their sum explains the 13,169,004 bytes of tags. Matching these bytes is a useful independent accounting check. The mathematical implications of the tags require the formal checker.

### A small example of the coverage logic

Consider a parent interval with integer endpoints $[-3,2]$ in one coordinate. The floor midpoint is $-1$. The two children use $[-3,-1]$ and $[-1,2]$. A state with scaled coordinate $-1$ belongs to both children. The proof may apply either implication at that point. A state with scaled coordinate $-0.8$ belongs to the right child even though the certificate never stores that real number. If the two leaves use different tests, each test must justify the same safety predicate for its own closed box. The argument then extends one coordinate at a time with the other seven intervals unchanged.

The split sequence locates a leaf, the endpoint key identifies its box, and the checked stream supplies the proof for that box. Swapping two leaf certificates could preserve every count while breaking this correspondence. The root source hash identifies the generated file, and `safe_global` carries the root safety result back to the original claim.

## 8. Closing the proof

The generated root theorem `safe` supplies the concrete instance of `BoxSafe`. The theorem `safe_global` in `Global.lean` applies the chart and pure-state reductions. Every remaining noncandidate would have an eligible representative in the root box, so it must satisfy strict inequality. Candidates attain the bound by the exact calculation. Strict concavity excludes all higher-rank minimizers. Thus the lower bound, the equivalence at equality and the cardinality statement follow together.

For a verification path that starts at the theorem rather than the generator, open `generated-tree/MergedAll.lean`, find `original` and follow its two inputs, `safe_global` and `safe`. One supplies the mathematical implication. The other supplies the result of checking this particular certificate. The [Lean guide](FORMALIZATION.md) explains how the recorded axiom checks relate to these declarations.

## 9. Earlier results and the two global proofs

We thank Jean-Philippe Bruneton for the Open Quantum Problems catalogue and the research on which this investigation builds. The 27 November revision of the ququart note includes three dimension-five results that shaped our initial work. [Theorem 2](https://github.com/jpbruneton/open_quantum_problems/blob/9c62ab05dca2c0527a3d046e90246c809c647191/research/entries/complete-mub-entropy-ququart/manuscript/complete-mub-entropy-ququart.tex#L160-L165) gives a certified lower bound of 10.2205 bits. [Theorem 5](https://github.com/jpbruneton/open_quantum_problems/blob/9c62ab05dca2c0527a3d046e90246c809c647191/research/entries/complete-mub-entropy-ququart/manuscript/complete-mub-entropy-ququart.tex#L518-L532) identifies the minimum on two-component supports and all 300 candidate rays. [Proposition 6](https://github.com/jpbruneton/open_quantum_problems/blob/9c62ab05dca2c0527a3d046e90246c809c647191/research/entries/complete-mub-entropy-ququart/manuscript/complete-mub-entropy-ququart.tex#L570-L578) gives a local estimate for density matrices around each of those rays.

We reran the lower-bound checks and used Proposition 6 in the initial three-component study. The remaining question was whether a state with at least three nonzero components in every basis could match or improve on the candidate value. The final Lean development establishes attainment and counting as in Section 2, proves the pure-state cap bound in Section 5 and covers the remaining domain by the certificate in Sections 6–8. The final Lean theorems take none of these earlier results as assumptions.

The [7 December research note](https://github.com/jpbruneton/open_quantum_problems/blob/47809ff9209d5e6f0ffdbee518010dfc02c849cd/research/entries/six-mub-entropy-ququint/manuscript/six-mub-entropy-ququint.tex) reports the same minimum and equality set. It uses a logarithmic estimate near a candidate and chord bounds in an integer branch-and-bound calculation. The present proof uses the linear cap estimate and Taylor lower bound described above. The local estimates differ in their ranges of validity and in their asymptotic behavior as $t$ tends to zero. A quantitative comparison of computational efficiency would require a common accounting of visited boxes, terminal leaves and arithmetic costs.

The [overview](README.md) gives the project timeline and describes how AI contributed to the AgentResearchTrails proof. The two proofs have separate certificates and verification procedures.
