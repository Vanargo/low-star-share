# Data contract and provenance

LSS-01 · 2026-12-14

Andrea Esuli, Alejandro Moreo Fernández and Fabrizio Sebastiani. [Learning to quantify: LeQua 2024 datasets, v3](https://zenodo.org/records/11661820), 17 June 2024, DOI 10.5281/zenodo.11661820. The record lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the creators, link the record and licence and describe any transformations. Retain the supplied credits. The proposed derived target sums the first two columns of the five-class reference. No archives are distributed here.

## Files checked during design

All three ZIP files were streamed into memory. The following byte counts and MD5 values were observed and matched the [v3 record](https://zenodo.org/records/11661820) at its published size precision. Every ZIP member was read through its end and row structure was checked. The MD5 values check correspondence with that release. They do not authenticate the publisher.

| File | Bytes | MD5 | Contents under T3/public/ |
|---|---:|---|---|
| [T3.train_dev.zip](https://zenodo.org/records/11661820/files/T3.train_dev.zip?download=1) | 189109215 | e64774c6cfddedc2f2d37f511d70243f | training_samples, training_prevalences.txt, label_map.txt, dev_samples, dev_prevalences.txt, dummy_dev_predictions.txt |
| [T3.test.zip](https://zenodo.org/records/11661820/files/T3.test.zip?download=1) | 860828927 | b2a9cf127d837d0f12e977fde8b24db4 | test_samples and dummy_test_predictions.txt |
| [T3.test_prevalences.zip](https://zenodo.org/records/11661820/files/T3.test_prevalences.zip?download=1) | 46796 | e3d802a3472e61b875f89a3c34f752ab | test_prevalences.txt |

The files require 1,049,984,938 compressed bytes in total. During development obtain the exact releases above, keep them zipped in separate input roles and record SHA-256 on arrival. Read named members directly. Reject duplicate paths, unexpected data members, corrupt archives and changed hashes. Do not fetch a newer version silently. Dummy files contain example predictions and must never serve as labels.

## Observations and checks still due

The product counts below combine the file census with the sampling design in [Esuli et al., §§ 2.2, 2.7](https://iris.cnr.it/retrieve/a72206ec-3765-4d8e-aaff-bf84dec06f22/LeQua2024.pdf#page=9). Each sample file had 201 lines including its header. Training files had 257 header fields, other sample files 256. The organisers used ELECTRA-Small representations. The model input is a vector of 256 numbers for each review.

| Role | Product files | Reviews | Available truth | Permitted use |
|---|---:|---:|---|---|
| Training | 100 | 20,000 | Individual ratings and product shares | Fit preprocessing, models and source frequencies |
| Development | 1,000 | 200,000 | Product shares | Test implementation, inspect failures, estimate precision |
| Final | 5,000 | 1,000,000 | Product shares in separate archive | Score only after prediction freeze |

In the training archive, `T3/public/label_map.txt` maps stars 1, 2, 3, 4, 5 to labels 0, 1, 2, 3, 4 respectively. Read this file before selecting columns. The three reference tables contained 101, 1,001 and 5,001 lines including headers. Their six fields correspond to the ID and five shares [organisers' format](https://github.com/HLT-ISTI/LeQua2024_scripts#the-submission-files-format). The structural pass did not use final reference values to fit or compare models.

For implementation, verify every header against the files, locate the training target by name, and verify feature order across roles. Require IDs 0 through the number of products minus one in each role, exactly once. Join within role by numeric file stem and reference ID. Never join by traversal order. Require 200 finite vectors per product. Preserve repeated observations. For reference shares require five finite numbers in [0,1] summing to one within 0.000001, each within 0.000001 of a multiple of 1/200. Reconstruct integer counts and check their sum. Compare training counts with all individual labels. Any inconsistency blocks use of that version until investigated.

The organisers describe disjoint products across roles. Verify distinct files and check identical full batches after sorting vectors. Count identical vectors within and across roles using a fixed numeric representation, ignoring labels. A vector match alone does not establish a repeated review. Report counts and investigate cross-role matches. A duplicate batch or evidence of reused labelled examples suspends the main comparison pending resolution. Do not remove difficult products.

## Limits

The source pool excluded short reviews and those with no helpful vote. T3 selected products with at least 200 reviews and used stratified sampling where needed [§§ 2.2, 2.7](https://iris.cnr.it/retrieve/a72206ec-3765-4d8e-aaff-bf84dec06f22/LeQua2024.pdf#page=5). Targets describe these samples. Original customer identities, original text and representativeness of all buyers cannot be recovered from this design. Public answers make this an archival evaluation. Physical separation in the workflow prevents routine leakage but does not make the test blind.
