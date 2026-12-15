# Estimating the low-rating share

LSS-01 · 2026-12-14 · Mathematical specification

## Population and notation

A product sample contains $n=200$ reviews. For review $i$, $Y_i$ is the star value from 1 through 5. The [archive](data.md) stores labels one below these values. Let $p_j$ be the observed fraction with $Y_i=j$. The target $t=p_1+p_2$ includes all reviews in the denominator. The number of low ratings is $nt$. Predictions are continuous shares. Do not round before scoring.

Write $r_i$ for the five probabilities assigned by one frozen classifier and $s$ for the mean of its predictions across all training reviews, with every coordinate positive. The map $G$ takes a vector $v$ to $(v_1+v_2,v_3+v_4+v_5)$. Apply $G$ to rows as well as to $s$. This preserves the same source information on both paths. The choice of model-based source means follows [Alexandari et al., §3.2](https://proceedings.mlr.press/v119/alexandari20a/alexandari20a.pdf#page=4). The empirical training label fractions are a sensitivity check.

## Adjustment

For $k$ categories let $A_{ij}=r_{ij}/s_j$. The estimator $M(r,s)$ maximises the following mean log likelihood over vectors $q$ with nonnegative entries summing to one.

$$
L(q)=\frac{1}{n}\sum_{i=1}^{n}\log\left(\sum_{j=1}^{k} A_{ij} q_j\right).
$$

If the distribution of review features given a rating stays fixed between source and target and the source probabilities are calibrated, Bayes' rule gives the density ratio $P_{target}(x_i)/P_{source}(x_i)=\sum_j r_{ij}q_j/s_j$. This motivates the objective [Alexandari et al., §§ 2.2, 3.3](https://proceedings.mlr.press/v119/alexandari20a/alexandari20a.pdf) and [Garg et al., Lemmas 1–2 and Theorem 1](https://arxiv.org/pdf/2003.07554#page=4). The fitting procedure does not guarantee these assumptions. Review dependence, weak separation and differences between products can invalidate this interpretation. We test the estimator against observed shares.

| ID | Estimate of $t$ | Purpose |
|---|---|---|
| CC | Fraction of reviews whose most probable star is 1 or 2 | Hard count, lowest star wins an exact tie |
| PCC | Mean of $r_{i1}+r_{i2}$ | Unadjusted reference |
| E | First coordinate of $M(Gr,Gs)$ | Group before adjustment |
| L | First coordinate of $G M(r,s)$ | Group after adjustment |
| B | First coordinate of $M(b,s_b)$ | Separate two-class model with low rating first and its own training mean |

Here $Gr$ denotes applying $G$ to each row. For B form the binary target directly from the training ratings, then place the low probability first explicitly. Only E versus L isolates order. B also changes the learning problem. Without adjustment, averaging and grouping commute by linearity. PCC must therefore agree in both orders.

## Why the order can matter

For the low group, the conditional feature distribution mixes one-star and two-star reviews with weights $p_1/t$ and $p_2/t$ when $t>0$. If these weights change and the component distributions differ, the group can change even when both components stay fixed. The same issue applies to the remaining three ratings. Conversely the five-share fit can be unstable when ratings are hard to distinguish. The [worked example](verification-plan.md#forty-reviews) separates this mechanism from any classifier training.

Maximising the two-group objective is equivalent to constraining the five-share solution to $q_j=s_j u_g/(Gs)_g$ for category $j$ in group $g$, with $u$ the two group shares. Substitution gives exactly the grouped log argument. Thus the optimised five-class likelihood cannot be lower than the constrained value on the same batch. This inequality is a numerical test. It gives no ordering of absolute errors against the true low share.

## Numerical contract

Use double precision. For fitted scores require strictly positive finite probabilities, row sums within $10^{-10}$ of one and all source means positive. Normalise only within that tolerance and record the maximum deviation. Preserve exact zeros in mathematical fixtures where the log arguments remain positive. No clipping of difficult source classes.

1. Minimise $-L$ from $s$ on the simplex using [SciPy SLSQP](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html), analytic gradient, bounds [0,1], equality constraint, `ftol=1e-12` and 1,000 iterations. A zero log argument is outside the domain. Reject infeasible outputs beyond $10^{-10}$. Project smaller roundoff excursions to nonnegative values and renormalise before diagnostics.
2. Compute $g=A^T(1/(Aq))/n$ with elementwise reciprocal. Require successful termination and $d=\max_j g_j-q^Tg\le 10^{-7}$, with negative roundoff tolerated to $10^{-12}$. By concavity $L(q^*)-L(q)\le d$ for any optimum $q^*$ [Jaggi, §2, sign reversed for maximisation](https://proceedings.mlr.press/v28/jaggi13.pdf#page=2). This bounds objective error only.
3. For each binary fit independently bisect the derivative along $(u,1-u)$ on [0,1]. Take the correct endpoint if the derivative has one sign. Otherwise halve the bracket 60 times. For five classes repeat the solve from uniform shares. Require the two low-share estimates to agree within $10^{-5}$ and $L(q_L)\ge L(q_{E,\mathrm{lifted}})-10^{-7}$. Also check that $A$ restricted to sum-zero directions has full column rank using columns $A_j-A_k$ for $j<k$ and a relative singular-value cutoff of $10^{-10}$. With positive log arguments full rank implies strict concavity on the simplex.
4. If the first fit fails a numerical check, repeat the affected optimisation and its cross-check once with the same starts, `ftol=1e-14` and 2,000 iterations. Retain the first diagnostics and allow only a complete passing retry. A flat objective, rank failure, disagreement or failed solver produces an explicit unresolved status. Retain the batch, reason and diagnostics. Do not substitute PCC or claim completeness. The tolerances are design choices to test on development data. They do not guarantee statistical accuracy.

Use the [protocol](experiment-protocol.md) for all fitting choices and inferential rules.
