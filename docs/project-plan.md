# Study plan

LSS-01 · Design 1.0 · 2026-12-14 · Implementation pending

## Decision and scope

An applied ML researcher needs to choose how to report a combined share from a model trained on finer categories. The first case is one or two stars out of all reviews on a product. The output will be a reproducible comparison and a local tool to inspect estimates from compatible scores. A team with complete ratings needs no estimator. The study does not establish commercial demand, identify unhappy people, measure sentiment independently of stars or evaluate an intervention.

The object is a sample of reviews of one product. The factor of interest is the position of a fixed grouping operation relative to adjustment for class frequencies. The research question is whether retaining distinctions within the groups reduces product-level absolute error. The primary hypothesis favours late grouping. Early grouping may have lower variance when the model struggles to distinguish neighbouring ratings. See [derivation](methodology.md) and [decision rule](experiment-protocol.md).

## Why this design

[LeQua T3](data.md) offers the same ordered scale for every product, published product-level answers and a separate training set. T1 and T4 discard three-star reviews and change the sampling design [Esuli et al., §§ 2.5–2.8](https://iris.cnr.it/retrieve/a72206ec-3765-4d8e-aaff-bf84dec06f22/LeQua2024.pdf#page=7). Comparing results across those tasks would change more than the grouping operation. A new text encoder would add another variable. Holding the representation and scores fixed makes the order comparison interpretable.

A second question is whether adjusting the scores helps at all. The unadjusted mean is a serious alternative given the T3 results in [§4.3](https://iris.cnr.it/retrieve/a72206ec-3765-4d8e-aaff-bf84dec06f22/LeQua2024.pdf#page=19). Prior evidence and the limits of the contribution are in the [review](evidence-review.md).

## Requirements and delivery sequence

| ID | Development step | Deliverable and exit condition |
|---|---|---|
| R1 | Validate the three input roles | Pre-freeze file inventory, label map, source checks and overlap diagnostics pass [V1](verification-plan.md#v1-inputs). Keep final answers out of fitting. |
| R2 | Implement the estimator and a score-only demonstration | The hand example and mathematical controls pass [V2](verification-plan.md#v2-estimation). |
| R3 | Fit the shared model and binary comparator | Development predictions, feature transformations and input digests satisfy [V3](verification-plan.md#v3-training-and-isolation). |
| R4 | Produce the five comparable estimates | Freeze the complete final prediction table before scoring. Verify all IDs and numerical diagnostics. |
| R5 | Score and interpret | Independent calculations agree under [V4](verification-plan.md#v4-evaluation). Document uncertainty, counterexamples and scope, even if inconclusive. |
| R6 | Deliver a usable local tool | A clean repeat, offline demo, input errors, resource record and public-file review pass [V5](verification-plan.md#v5-release). |

The first release excludes network services, training a language model, raw review ingestion and live deployment. A future study with new products or a second corpus is required to assess transfer. Independent reruns must identify who ran what on which artifacts. An internal repeat alone does not establish external validation [ACM SIGSIM PADS, reproducibility guidance](https://sigsim.acm.org/conf/pads/2026/blog/artifact-evaluation/).

## Change control

Before final evaluation, preserve the protocol, inputs, software versions and prediction identity as described in the [architecture](architecture.md). Record each material change with its date, rationale, affected requirements, results already visible and whether a fresh test is needed. A change guided by final answers creates an exploratory analysis. Do not overwrite the original comparison.

The design is ready for implementation when each requirement has an input, a procedure, a check and a failure action. Executable verification and empirical conclusions belong to later milestones.
