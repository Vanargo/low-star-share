# Evidence and scope of the contribution

LSS-01 · Focused review · 2026-12-14

## What the comparison can add

The proposed contribution is a paired estimate of the cost or benefit of combining star probabilities **before** versus **after** a likelihood adjustment. E and L use the same five scores, the same source population, all three-star observations and the same product-level target. See [mathematical specification](methodology.md). The experiment is capable of finding no useful difference.

The following sources establish the components. None of the passages reviewed reports this exact contrast on LeQua 2024 T3. That is a bounded search finding. The project claims neither a new general estimator nor priority over all prior work.

| Source and location | What it establishes | Effect on this design |
|---|---|---|
| Esuli, Moreo, Sebastiani & Sperduti, [LeQua 2024 overview](https://iris.cnr.it/retrieve/a72206ec-3765-4d8e-aaff-bf84dec06f22/LeQua2024.pdf), §§ 2.2, 2.5–2.8, 4.3 | Original sampling, features, tasks and ordinal evaluation. Unadjusted probability averaging was competitive in T3. | Reuse the T3 product split and keep PCC. A strong full-distribution result need not minimise error at one cutoff. |
| Da San Martino, Gao & Sebastiani, [QCRI at SemEval-2016 Task 4](https://alt.qcri.org/tools/quantification/paper/SEMEVAL2016_qcri.pdf), §§ 3–4.1 | Binary probability averaging and a tree of binary quantifiers for ordered tweet labels | Category splitting has precedent. A learned tree of binary models changes the underlying predictors. |
| Bunse, Moreo, Sebastiani & Senz, [Regularization-based methods for ordinal quantification](https://link.springer.com/article/10.1007/s10618-024-01067-2), §§ 4.2–4.3 | Describes likelihood-based adjustment and quantification trees alongside ordinal methods | Supports comparison with simpler alternatives. This project fixes one cutoff and uses the same base scores. |
| Pérez-Mon, del Coz & González, [Quantification via Gaussian Latent Space Representations](https://arxiv.org/pdf/2501.13638#page=8), preprint, pp. 8–12 | Uses T3 and the ordinal competition loss in an end-to-end approach | A relevant same-data comparator for scope. Its architecture and target differ from E versus L. |
| Alexandari, Kundaje & Shrikumar, [ICML 2020](https://proceedings.mlr.press/v119/alexandari20a/alexandari20a.pdf), §§ 2.2, 3.2–3.3 | Likelihood, estimation of source proportions and concavity | Use one objective and define both source means consistently. Direct constrained optimisation replaces iterative EM in our design. |
| Garg, Wu, Balakrishnan & Lipton, [A Unified View of Label Shift Estimation](https://arxiv.org/pdf/2003.07554#page=4), v3, Lemmas 1–2 and Theorem 1 | Identifiability and calibration conditions | Check numerical degeneracy. No assumption that products satisfy the population theorem. |
| González, Moreo & Sebastiani, [Binary quantification and dataset shift](https://link.springer.com/article/10.1007/s10618-024-01014-1), abstract and §§ 1–3 | Performance under changes in class proportions need not extend to other distribution changes | Treat within-group composition as a diagnostic and avoid generalising to arbitrary product domains. |

## Evaluation safeguards

The [official evaluator](https://github.com/HLT-ISTI/LeQua2024_scripts/blob/main/evaluate.py#L38-L49) supplies a second calculation of binary absolute error after grouping. Its [T3 measure](https://github.com/HLT-ISTI/LeQua2024_scripts/blob/main/evaluate.py#L73-L97) uses four cumulative differences. The second difference alone is our primary per-product error after unit conversion. The other three can change the ranking.

[Scikit-learn's leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) supports fitting transformations only on training examples. [DoD Manual 5000.101, 9 December 2024, §3, p. 8](https://www.esd.whs.mil/Portals/54/Documents/DD/issuances/dodm/5000101p.PDF#page=8) provides a stricter example of separating development and independent assessment data. We adopt separation of roles and explicit checks for overlap. Public archival answers and an internal team cannot meet the stronger condition of a genuinely independent hidden evaluation. No compliance claim is made.

The [NeurIPS checklist](https://neurips.cc/public/guides/PaperChecklist) and [ACM SIGSIM PADS artifact guidance](https://sigsim.acm.org/conf/pads/2026/blog/artifact-evaluation/) inform reporting and rerun requirements. They are not ratings of this project. The exact margin, model settings and thresholds are project choices. Their consequences are addressed by the [protocol](experiment-protocol.md).

## Search record

The design review asked whether aggregation order had already been isolated for ordered review labels with common predictions. It covered English and Russian discovery queries with no publication-year restriction, through 14 December 2026. Channels included web search, arXiv literature search, publisher pages, the organisers' paper, repository and dataset. Screen for an ordered-label split, likelihood adjustment, use of T3 or a direct methodological constraint. Exclude unrelated meanings of quantification, consumer dashboards and item classification alone. Compare by target, unit, representation and adjustment. Treat versions of the same study as one line of evidence, matching title, authors and DOI where available.

The table records a repeat search during design. Counts refer to returned result headings, including duplicates and multiple passages, not to unique papers or total search hits.

| Channel | Exact query | Headings |
|---|---|---:|
| Web | "ordinal quantification" "binary quantifiers" aggregation sentiment Frank Hall SLD | 16 |
| Web | "LeQua 2024" "T3" sentiment quantification binary reviews grouping ratings EM | 18 |
| Web | "label shift" "coarse" "fine-grained" classes superclass aggregation likelihood quantification binary | 18 |
| Web | "ordinal quantification" thresholds compare binary EMQ with multiclass prevalence merging classes quantification | 16 |
| arXiv | "LeQua" T3 ordinal quantification review distributions grouped categories binary | 12 |
| arXiv | label shift quantification aggregation coarse classes maximum likelihood subclass distribution change | 12 |
| Web | квантификация долей классов машинное обучение порядковые оценки отзывов LeQua агрегация классов | 18 |
| Web | "Regularization-based methods for ordinal quantification" "LeQua 2024" quantification ordinal groups 2025 2026 | 14 |
| Web | "Low Star Share" quantification GitHub ratings star share | 14 |
| Web | "10.1007/s10618-024-01067-2" OR "10.1007/s10618-024-01014-1" corrections retraction erratum quantification | 18 |

The overview and the Bunse paper guided a backward check of early tree approaches and the likelihood method. A follow-up title search and a T3 search looked for subsequent applications. Consulted the publisher pages of both 2024 journal articles for status and used identified versions of the preprints. No formal retraction clearance or exhaustive forward citation census was performed. Repeated searches mostly returned the same task reports, other metrics or unrelated classification work. This supports a focused project comparison, not a systematic review. Recheck for an exact match before publishing any novelty claim. If found, frame the work as a replication or state the additional condition tested.
