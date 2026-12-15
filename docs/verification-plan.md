# Verification and acceptance

LSS-01 · Test specifications, 2026-12-14. Only the design-stage file census in [data](data.md) and arithmetic examples have been checked. Software checks remain pending.

## Forty reviews

A constructed example isolates grouping. The source probabilities averaged over the training population are $s=(.2,.2,.2,.2,.2)$. There are five possible model output rows. Each row has source frequency 1/5, which reproduces $s$. In the target sample the multiplicities change.

| Row | 1 star | 2 stars | 3 stars | 4 stars | 5 stars | Target count |
|---|---:|---:|---:|---:|---:|---:|
| A | .75 | 0 | .25 | 0 | 0 | 11 |
| B | 0 | 1 | 0 | 0 | 0 | 4 |
| C | .25 | 0 | .75 | 0 | 0 | 9 |
| D | 0 | 0 | 0 | 1 | 0 | 8 |
| E | 0 | 0 | 0 | 0 | 1 | 8 |

**Late grouping.** The row matrix is doubly stochastic and invertible. Multiplying it by $(.30,.10,.20,.20,.20)$ gives exactly $(11,4,9,8,8)/40$. The corresponding categorical likelihood thus matches the observed frequencies at its maximum. The low share is 0.40.

**Early grouping.** For low share $u$, set $f_z(u)=zu/.4+(1-z)(1-u)/.6$. The total log objective is $11\log f_{.75}+4\log f_1+9\log f_{.25}+16\log f_0$. Its derivative at 0.40 is −6.25. For $0<u<1$ the derivative has the sign of $16+104u-544u^2+280u^3$ after clearing positive denominators. The derivative decreases strictly and changes sign between 0.33689735 and 0.33689736. Thus E gives about 33.69%. Directly, PCC gives $14.5/40=0.3625$ and CC gives $15/40=0.375$. There are no observed target ratings in this example. The example establishes a difference in estimates only. It cannot establish an accuracy ranking.

## V1 Inputs

Check the [data contract](data.md) for all members. Inject invalid hashes, duplicate member names, swapped headers, missing IDs, duplicate IDs, truncated rows, unexpected ratings, nonfinite features and invalid probability sums. Each must fail with role and field identified before fitting or scoring. Confirm reference joins survive shuffled rows. Confirm the label map explicitly, including three stars in the denominator.

## V2 Estimation

- Check the example above to $10^{-5}$ absolute share tolerance for fitted methods and $10^{-12}$ for direct arithmetic. Fixtures with zeros use the mathematical interface. User score input remains strictly positive.
- With all five one-hot rows represented, both adjustments must equal the observed low frequency. With identical score rows equal to the source mean, the adjustment is unidentified. Require unresolved status. Empty batches and zero source frequencies must fail.
- With equal target and source score means and full rank, both paths must reproduce source group shares. Test permutation of reviews, repeating the whole batch and exchanging category labels within a group along with their source means. For CC use a separate tied-maximum case to check the tie rule.
- Check directional derivatives at interior points against centred differences with step $10^{-6}$ and absolute tolerance $10^{-6}$ on well-scaled fixtures. Check the likelihood ordering, binary derivative root, simplex, rank, second start and gap in [numerical contract](methodology.md#numerical-contract). A solver success flag alone cannot pass.
- On a constructed product with known shares, verify $G(\operatorname{mean}r)=\operatorname{mean}(Gr)$ to $10^{-12}$. For a two-class fit with a strictly monotone objective, check the exact endpoint.

## V3 Training and isolation

Fit with training data only. Log accessed roles. Withhold development and final answers and verify fitting still succeeds. Alter development labels in an isolated fixture and verify unchanged model weights. Change a single score and require the frozen prediction digest check to fail. Check that swapped binary probability columns are detected. Require equal model and per-batch score digests for CC, PCC, E and L. Test convergence failures and interrupted runs. Keep incomplete runs unscoreable.

## V4 Evaluation

For each product independently form the two vectors $(t,1-t)$ and $(\hat t,1-\hat t)$. The mean absolute difference of their two components equals $|t-\hat t|$. Compare 100 times the organisers' [absolute_error](https://github.com/HLT-ISTI/LeQua2024_scripts/blob/main/evaluate.py#L38-L49) against our product error to $10^{-9}$ points. Use a recorded upstream revision locally. The T3 command reports a different measure. Only for full five-share predictions, compare the mean of four absolute cumulative-share differences with [their T3 function](https://github.com/HLT-ISTI/LeQua2024_scripts/blob/main/evaluate.py#L73-L97) to $10^{-10}$ before display rounding.

Recalculate mean paired error differences from exported rows with separate arithmetic. On three products with $d=(-1,0,4)$ the mean is 1. Enumerate the 27 equally likely ordered bootstrap draws of size three. The exact support runs from −1 to 4, with mean 1 and mass 1/27 at each endpoint. Check paired resampling against that enumeration using a supplied index table. Test all interval decisions including exact boundaries, unresolved pairs and changed secondary seeds. An interval [0.5,0.8] does not clear the margin. An interval [−0.5,0.5] is inside tolerance.

## V5 Release

From a clean environment, reproduce the demo and final study using recorded dependencies and commands. Require matching input identities, IDs, statuses, training settings, counts and verdicts. For repeated runs on the pinned platform require estimates within $10^{-5}$ in shares and summary errors and interval endpoints within 0.002 points. Explain larger differences before release. Verify that changing a working directory, losing connectivity after setup or supplying a pre-existing output directory cannot overwrite an accepted run.

A reviewer should be able to find input requirements, run the demo, interpret uncertainty, identify a rejected file and reproduce a headline number without reading source code. Test this walkthrough, measure time and peak memory, check public files for private information and publish known limitations. Record whether a repeat was internal or external. Unmet release checks keep release status open.
