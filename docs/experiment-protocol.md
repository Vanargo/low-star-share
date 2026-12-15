# LSS-01 · Experiment protocol

Version 1.0 · 2026-12-14 · Prespecified design for an archival study. No registration with a third party, training, scoring or performance measurement has taken place. Public T3 results for the original task informed the choice of baselines. This study has a different target.

## Question and hypotheses

Does adjusting five shares before adding the first two (L) reduce mean absolute error compared with combining the same probabilities first (E)? The [method definitions](methodology.md) and [input rules](data.md) form part of this protocol. The target is the fraction of ratings at or below two stars within each product sample.

The primary contrast is positive when L helps. The scientific hypothesis is a positive contrast. The design decision requires a gain exceeding **0.5 percentage points**. One review in 200 changes the observed share by that amount. This is a declared unit-based preference for the study, not a measured business benefit or a lower bound on possible average differences. Report the same estimates against 0 and 1 point as sensitivity checks. Never replace the primary margin after seeing results.

## Locked sequence

1. **Training.** Use the 100 training products only. Stack all 20,000 reviews with equal weight. Fit [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html) per feature with centring and unit variance on these rows. Train [logistic regression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) with intercept, L2 penalty, `C=1`, `lbfgs`, tolerance $10^{-8}$, maximum 5,000 iterations, no class weights and no random split. Use multinomial loss for five stars and binary loss for B. Share the fitted preprocessing. Treat convergence warnings as failures. Verify probability order and record the training means. Fix numerical libraries to one thread. Use CPU only.
2. **Development.** Run all [verification checks](verification-plan.md) on constructed cases and the 1,000 development products. Estimate paired differences on development only for diagnostics, using the development product count as denominator. Do not select a method or tune C using the final set. Development is for debugging, checking feasibility and measuring precision. The primary models are fixed. Any needed revision gets a new protocol version before freezing.
3. **Precision planning.** Use all eligible products. Record development standard deviation $s_d$ of the paired differences and the approximate half-width $1.96 s_d/\sqrt{5000}$ under comparable independent products. At $s_d=10$ points this would be about 0.277 points. This is a hypothetical calculation. If precision looks poor, retain the margin and report the limitation.
4. **Freeze.** Save code revision, environment, protocol, input hashes, trained parameters, all settings and all estimates for 5,000 products, including sensitivities. Generate predictions without opening the final reference archive. Preserve the digest of this record separately before scoring, following [the run contract](architecture.md). A structural archive read during planning did not supply model inputs.
5. **Score once.** Verify the frozen artifacts and then join the published final shares by product ID. Report actual product counts and failure reasons for every method. Missing or invalid reference data, any unresolved primary pair, changed inputs or broken isolation blocks the primary verdict. Secondary failures prevent conclusions about those methods. Never fill gaps from another estimator. Retain the failed run.
6. **Repeat.** A repeat from a clean environment checks implementation reproducibility. It supplies no additional independent products.

## Product-level analysis

For product $i$ and method $m$, compute $e_{im}=100|\hat t_{im}-t_i|$ in percentage points. Let $d_i=e_{iE}-e_{iL}$ and $D=\sum_i d_i/5000$. Use full precision. Report every method's mean error, median, 90th percentile, signed mean bias and unresolved count. For E and L report $D$, the counts of positive, negative and zero differences, and a plot of paired differences. Display rounded values only after classification.

Use 20,000 paired bootstrap resamples of 5,000 product indices with replacement, equally weighted. Use NumPy PCG64 seeded with 20261214, ascending numeric IDs, consecutive blocks of 100 replicates, and linear empirical quantiles at 0.025 and 0.975 of the replicate means. Use the same index sequence for secondary contrasts. The [paired percentile procedure](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) keeps predictions for one product together. Record the software version. Check stability with seed 20261215. If the primary decision changes, report it as unstable and withhold a preference.

The archive mean is exact for this set once predictions are fixed. The interval describes sensitivity to sampling similar products, conditional on the trained model and approximate independence across products. Shared authors, categories and selection effects may violate this assumption. It does not cover retraining, future drift or arbitrary deployment populations. Never treat a million reviews as independent product comparisons.

## Decision rule

Apply in this order to the unrounded interval $[a,b]$ for E minus L, subject to all primary checks.

| Condition | Allowed conclusion |
|---|---|
| $a>0.5$ | L cleared the study margin against E |
| $b<-0.5$ | E cleared the study margin against L |
| $a\ge-0.5$ and $b\le0.5$ | Interval confined to the stated tolerance |
| All other intervals | Evidence insufficient to resolve the margin |

Report whether zero is inside the interval separately. The tolerance case carries no claim of formal equivalence. A gain over the other adjusted method alone does not justify using adjustment. Show PCC minus E and PCC minus L alongside CC and B errors. These comparisons are descriptive. No selection of a universal winner or additional confirmatory tests.

## Secondary checks

- **Mechanism.** For products with low ratings, compare the observed one-star fraction within the low group with its training counterpart. Summarise $d_i$ by absolute change in [0,0.10), [0.10,0.25), [0.25,1]. Show products with zero low reviews separately. Repeat restricting to at least 10 low reviews to expose unstable ratios. These are outcome-defined diagnostics, unavailable at prediction time. No causal inference.
- **Stability.** Repeat E and L for `C=0.1` and `C=10` with otherwise identical settings and respective training means. At the primary C also repeat with empirical training label fractions for both. Report changes of sign, dispersion, unresolved cases and any loss of the margin. These checks do not replace the primary comparison.
- **External arithmetic.** Cross-check the primary errors against the organisers' binary absolute-error function. For five-way L and unadjusted five-way means compute the original T3 score separately. Do not assign leaderboard positions [organisers' evaluation](https://github.com/HLT-ISTI/LeQua2024_scripts).

Preserve failures and negative results. Report deviations, compute cost and precision limits in the spirit of [NeurIPS checklist, items 1–8](https://neurips.cc/public/guides/PaperChecklist).
