# Local tool design

LSS-01 · 2026-12-14 · Proposed interface. No commands are implemented yet.

## Execution model

Use 64-bit Python 3.12 on Windows, NumPy for arrays and random draws, scikit-learn for scaling and classification, SciPy for constrained optimisation and the standard library for ZIP, CSV, hashes, JSON and a static HTML report. Keep the environment isolated. Pin exact tested builds and transitive dependencies before the first frozen run. Verify installation and record the operating system, CPU, numerical libraries, thread limits, wall time and peak resident memory. See [training choices](experiment-protocol.md) and [solver specification](methodology.md#numerical-contract).

A local command-line interface separates research steps and works offline after setup. Static reports can be inspected without running a service. A notebook may illustrate findings later, but must not be required to reproduce them. A hosted service would expose input scores to a network without contributing to the research question.

Stream ZIP members one product at a time. The 20,000 by 256 training matrix occupies 40,960,000 bytes as float64. One 200 by 256 batch uses 409,600 bytes. Holding one million vectors together would require 2,048,000,000 bytes before overhead. The memory figures are arithmetic for arrays, not peak usage. Persist vector fingerprints on disk if needed. Avoid multiple workers and unbounded report tables. Recheck free resources before the full run. If memory is inadequate, reduce buffering and resume from a verified stage without reducing the study population.

## Interface contract

Each operation takes an unused output path under `runs/`. Data are local under `data/`. Paths below refer to roles, not public downloads triggered by the tool.

| Operation | Inputs | Durable outputs |
|---|---|---|
| demo | Built-in 40-review fixture | Estimates, checks and report |
| audit | Training/development and final feature ZIPs, no final answers | Inventory, validation and overlap diagnostics |
| fit | Passed audit, training ZIP and fixed settings | Numeric preprocessing, weights, intercepts, class order, source means and settings |
| predict | Fit record, feature ZIP and role (development or final) | Product estimates for all methods and variants, numerical diagnostics, score digests |
| freeze | Successful audit, fit, development checks and complete final prediction records including explicit failure statuses, no answers | Manifest covering inputs, protocol, environment, code and predictions |
| score | Frozen run, separately retained digest and final answer ZIP | Paired errors, decision, sensitivity tables and offline report |
| verify | Completed run, digest and matching inputs | Recalculation and integrity report |
| review | User scores and source means | Estimates CC, PCC, E and L plus diagnostics, no accuracy verdict |

For development, a separate evaluation path accepts only development predictions and the development reference within the first archive. Never give training or prediction components a final answer path. The scoring adapter verifies the final reference ZIP separately and adds its hash to the evaluation record. The original prediction manifest remains unchanged.

## User data and outputs

Use UTF-8 comma-separated files with decimal points. Scores have header `product_id,review_id,p1,p2,p3,p4,p5`. Each row represents one review with probabilities ordered by stars 1 through 5. IDs are nonempty strings, unique as a pair. The source file has exactly one row with header `p1,p2,p3,p4,p5` and probabilities averaged over the model's training set. Require both files to describe the same fixed model, order and scaling. The operator must confirm their provenance. Numeric checks cannot establish compatibility.

Apply the [numerical contract](methodology.md#numerical-contract). Reject malformed rows, extra columns and duplicate keys. Preserve repeated scores with distinct keys. Group by product without assuming input sort. Flag sizes other than 200 as outside the benchmark. No raw text, customer identifiers, training of B or ground truth required in review mode. Do not rank methods without answers. Escape report text and keep individual predictions private.

Output one row per product, method and variant with fields `product_id,n,method,variant,low_share,status,reason`. Keep full precision in the table and display percentages in the report. An unresolved row has an empty estimate and a specific reason. Store solver diagnostics and five-way distributions separately where applicable. Scored rows add true share, signed and absolute error in points. Include a machine-readable summary with all decision inputs, seed, product counts, excluded or failed cases and status. A valid inconclusive result is a successful computation.

## Identity and recovery

Write a new run as incomplete until all required files pass validation. Refuse existing destinations. Save only plain numeric arrays and documented metadata. Do not load arbitrary executable model objects. Each manifest records a schema version, stage, role, time in UTC, relative input names, SHA-256 digests, code revision and clean-tree status, environment, arguments, seeds, upstream manifests, output hashes and status. Hash the exact saved manifest bytes separately. Before final scoring preserve that digest and date in a separate read-only record or a local Git commit with no confidential data. A hash can reveal later changes. It cannot prove who saw the answers or when.

Return 0 for a valid result including an inconclusive comparison, 2 for invalid input or destination, 3 for integrity or isolation failure and 4 for resource or numerical failure blocking a required result. Preserve failed directories and diagnostics. Correct the cause and restart the failed stage into a new directory. A changed input invalidates all downstream artifacts. Record every post-freeze change under [change control](project-plan.md#change-control).
