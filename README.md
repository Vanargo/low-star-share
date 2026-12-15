# Low Star Share

[По-русски](README.ru.md) · [Study design](docs/experiment-protocol.md) · [Worked example](docs/verification-plan.md#forty-reviews)

**When should a model combine one- and two-star reviews to estimate their share?** A model gives each review five probabilities. We can combine the two low ratings before adjusting for the mix of reviews on each product, or estimate all five shares first and add the two lowest. Both calculations start with exactly the same predictions.

Imagine two products with 20 low ratings in 200 reviews each. One has mostly one-star reviews, the other mostly two-star reviews. Even if their low shares match, the language of those reviews may differ. Combining categories early could hide that difference. Keeping five separate estimates could also make the calculation less stable.

## What will be measured

The study will compare the error in the estimated percentage of low ratings for each of 5,000 products in [LeQua 2024 T3, §2.7](https://iris.cnr.it/retrieve/a72206ec-3765-4d8e-aaff-bf84dec06f22/LeQua2024.pdf#page=9). Three-star reviews stay in the denominator. The reference is the share among the 200 sampled reviews of that product. Each product counts once. We will also check whether either adjustment improves on averaging the original probabilities.

**Design stage · 14 December 2026.** The three [source archives](https://zenodo.org/records/11661820) passed file and structure checks. There is no trained model, measured advantage or runnable release yet. The [example](docs/verification-plan.md#forty-reviews) is a mathematical check.

## Intended use

An analyst who has model scores but lacks ratings can compare estimates for a batch. If ratings are known, count them directly. The planned tool takes numeric inputs. It cannot infer customer satisfaction from raw text or represent buyers who left no review.

- [Scope and milestones](docs/project-plan.md) · [Prior work and limits](docs/evidence-review.md)
- [Data and attribution](docs/data.md) · [Equations](docs/methodology.md)
- [Tool design](docs/architecture.md) · [Verification and acceptance](docs/verification-plan.md)

The project uses the public T3 benchmark for a different question. Its primary score cannot be compared directly with the competition leaderboard.
