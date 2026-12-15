# Release checks and study history

15 December 2026 · LSS-01 · software 1.0.0

## Study record

The original [protocol](experiment-protocol.md) and [test specification](verification-plan.md) were saved in revision `68f7903`. They describe the design stage. The first development run failed the numerical gap check on 81 distinct primary pairs. The [approved amendment](amendment.md) in `4d8facc` preceded final prediction and retained the decision rule. The updated development run resolved all products. Its paired standard deviation of 5.7593 points implied a planning half-width of 0.1596 points under comparable independent sampling. The actual interval appears in [results](results.md). In final prediction, 1,125 early and 3,588 late estimates needed the tighter retry. All passed.

The first run trained in `f16aecc`, predicted final shares in `1059348` and froze the record at `4a4e01f` before obtaining the answer archive for scoring. The independently stored local digest was dated 2026-12-15 04:49:25 UTC. The public data had already undergone a structure check at design time. This was an archival study with a local record, without third-party registration or blinding.

| File or record | SHA-256 of local bytes |
|---|---|
| Frozen manifest | `f6bbe07e96ee4b0f29974c2678e541a12794c40fb5de8ecce047dd4661d898a7` |
| Final predictions CSV | `72d4f8223a936745a3a0bec52827ddb727b3b298526d2f659820e86a5b58fc38` |
| Final reference ZIP | `303d844231765c1f1385679c99d2077aeac04b9d4f9660b2ad40e586abdd3b68` |
| Scored errors CSV | `7fc721c05ff152bfcc1679ebf2450ad0ad1704c2b1535f02387c6221cb5b7219` |

**Post-freeze correction.** The first score attempt calculated the error table and then failed before producing the interval. A local list of method comparisons shadowed the product match mapping. Revision `077dfb8` renamed the list and added a [regression test](../tests/test_scoring.py). The failed output was retained locally. Reprocessing the identical frozen forecasts gave byte-identical error tables in the failed, completed and verification runs. No model, prediction, contrast, rule or threshold changed. The successful calculation completes the original comparison.

## What was checked

- [Data audit](../results/audit.json) and [training overlap](../results/overlap.json) cover every input row. Reference counts agree with the labelled training rows. Both exact overlap checks use numeric feature values, ignoring labels.
- [Input tests](../tests/test_inputs.py) include changed archives, a wrong label map, convergence warnings, missing development answers and altered development answers. The training member reads and fitted coefficients were unchanged across the last two cases. [Estimation tests](../tests/test_model.py) check analytical examples, permutations, rank, endpoint and gradient behaviour.
- [Evaluation tests](../tests/test_analysis.py) check enumerated paired draws, boundary decisions, altered output, interrupted runs, duplicate IDs and HTML escaping. The 15 automated tests include the post-freeze regression case. The upstream evaluator can emit two Python warnings about backslashes in its documentation.
- The [evaluation routine](../lowstar/analysis.py) checked every absolute error and the five-class scores against the [pinned evaluator](https://github.com/HLT-ISTI/LeQua2024_scripts/tree/bb5f569a6fc127d122febb758b1abaf72b140a1c). A separate [decimal calculation](../check_means.py) confirmed the five reported means and primary mean difference directly from the archive and predictions.
- The second installation used a new environment on the same host and the same archives. Training and prediction read only their assigned members. The [demo](reproduce.md), audit, numeric model, both prediction tables and diagnostics, overlap tables, development and final summaries, error table and graph matched byte for byte between runs. This was an internal repeat. There was no external replication.

## Resources

Windows Server 2019, x64, Python 3.12.0, single numerical thread, [pinned packages](../requirements.txt). Wall times below are per stage. Memory is the Windows process peak working set observed by the end of the first run's stage. Some stages shared a process and some tasks overlapped. These measurements do not support speed comparisons.

| Stage | First run, seconds | Repeat, seconds | First process peak, MiB |
|---|---:|---:|---:|
| Audit | 53.57 | 55.05 | 201.7 |
| Training matches | 55.46 | 51.11 | 77.7 |
| Product pairs | 56.36 | 53.97 | 128.1 |
| Fit | 109.31 | 102.99 | 308.3 |
| Development prediction after amendment | 28.94 | 28.57 | 111.6 |
| Development evaluation | 1.21 | 1.61 | 136.9 |
| Final prediction | 137.48 | 156.41 | 142.4 |
| Freeze | 2.71 | 2.79 | 120.5 |
| Completed scoring | 9.42 | 10.44 | 157.9 |

The table excludes downloads, installation, failed runs, testing and separate verification. Full records contain local paths and are kept outside the public tree. Follow [reproduction instructions](reproduce.md) to create new records.
