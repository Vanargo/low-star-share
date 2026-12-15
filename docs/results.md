# Does the grouping order matter?

**LeQua 2024 T3 · LSS-01, protocol 1.0 with [amendment 1.1](amendment.md) · 15 December 2026**

On 5,000 archived product samples, adjusting all five shares before adding one and two stars did not clear the 0.5 percentage point margin. Early grouping had a slightly lower mean absolute error. The largest observed difference among the main approaches was between adjusted and unadjusted estimates.

## What was measured

For each product the reference was the fraction of its 200 sampled reviews rated one or two stars. Three-star reviews stayed in the denominator. One five-class model supplied the same probabilities to the first four methods below. A separate binary classifier supplied B. Each product received equal weight. See [training and analysis](experiment-protocol.md), [equations](methodology.md) and [input provenance](data.md).

| Method | Mean absolute error | Median | 90th percentile | Signed bias |
|---|---:|---:|---:|---:|
| Most likely star, CC | 5.932 | 4.500 | 12.500 | +0.888 |
| Mean probability, PCC | 6.434 | 5.012 | 13.451 | +0.976 |
| Early grouping, E | 9.607 | 7.215 | 20.692 | +2.050 |
| Late grouping, L | 9.750 | 7.280 | 21.110 | +1.554 |
| Binary model with adjustment, B | 9.822 | 7.374 | 21.014 | +2.059 |

All numbers are percentage points. Positive bias indicates overestimation. All 55,000 method and variant rows were resolved. Values are rounded for display. See [full results](../results/summary.json) for the numerical inputs to every decision.

## Primary comparison

The mean of early minus late absolute error was **−0.1428 points** (product standard deviation 6.1042). The 95% paired percentile interval from 20,000 resamples was **[−0.3125, +0.0274]**. Repeating with the second seed gave [−0.3142, +0.0236]. Both intervals include zero and fall within ±0.5 points. The direction is inconclusive at a zero margin. At a one-point margin the interval is also within tolerance. These results do not prove equivalence.

![Histogram of paired error differences](../results/differences.svg)

Each bar counts products. Positive values favour late grouping. Late grouping was closer on 2,637 products, early on 2,351, with 12 exact ties. Counts reflect unrounded computation. A further diagnostic found 82 differences below 0.00001 points in magnitude, including the ties. Tiny differences can change the counts. Larger misses can outweigh a higher win count.

For example, product 3850 had 11% low ratings. E estimated 9.30%, L estimated 53.10%. For product 2584 the reference was 41%, E estimated 89.57% and L estimated 53.01%. These are the two extremes in the paired comparison. They illustrate why a small average difference cannot guarantee similar estimates on one product.

## Other comparisons

PCC had lower average error than E by 3.173 points (paired interval for PCC minus E [−3.398, −2.943]) and L by 3.316 points ([−3.541, −3.089]). CC had the lowest observed mean. These comparisons are descriptive. A different classifier or review population can change them. The original T3 measure over all five categories gave 0.06659 for PCC and 0.11167 for L. That measure averages four cumulative differences. The low-star question uses only the second cutoff, expressed in points. See the [organisers' code](https://github.com/HLT-ISTI/LeQua2024_scripts/blob/bb5f569a6fc127d122febb758b1abaf72b140a1c/evaluate.py).

| Adjustment setting | E minus L | Standard deviation | 95% paired interval |
|---|---:|---:|---:|
| C = 0.1 | −0.244 | 6.482 | [−0.425, −0.065] |
| C = 1 | −0.143 | 6.104 | [−0.312, +0.027] |
| C = 10 | −0.136 | 5.953 | [−0.301, +0.029] |
| C = 1 with observed training frequencies | −0.143 | 6.104 | [−0.312, +0.027] |

All three secondary intervals stayed within the primary margin. Only the stronger penalty excluded zero. That setting was a planned sensitivity check. The original comparison remains primary.

## Within-group composition

The table groups products by how far the one-star fraction among low ratings moved from the training fraction. The last two columns require at least ten low ratings to reduce the influence of small denominators.

| Absolute change | Products with low ratings | Mean E minus L | At least ten | Mean E minus L |
|---|---:|---:|---:|---:|
| Below 0.10 | 2,739 | −0.105 | 2,708 | −0.111 |
| 0.10 to below 0.25 | 1,885 | −0.057 | 1,847 | −0.072 |
| 0.25 or more | 365 | −0.853 | 312 | −0.938 |

Eleven products had no low ratings (mean −0.578). The largest change group did not show the hypothesised late advantage. Group membership requires true ratings and cannot guide prediction. These associations do not identify a cause.

## Dependence and scope

The [overlap audit](../results/overlap.json) found 382 rows matching training among one million final rows. No entire batches matched. Some matches concentrated in product pairs, including 93 distinct rows in one training/test pair and 190 in one development/test pair. Review identity remains unknown. The [pre-scoring amendment](amendment.md) retained the full archive and specified two diagnostics.

| Products retained | Count | Mean E minus L | Change from full mean |
|---|---:|---:|---:|
| All | 5,000 | −0.14282 | 0 |
| No exact training matches | 4,983 | −0.14014 | +0.00268 |
| No training or development matches | 4,857 | −0.14625 | −0.00343 |

The mean changed little under either exclusion. Dependence may remain. The interval describes resampling similar products with the trained model fixed, assuming approximate independence. It cannot cover shared reviewers, retraining or future drift. The archive contains selected reviews of frequently reviewed products. Results do not measure satisfaction among all buyers. See [verification and run history](validation.md).
