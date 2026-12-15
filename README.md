# Low Star Share

[По-русски](README.ru.md) · [Results](docs/results.md) · [Run locally](docs/reproduce.md) · [Study design](docs/experiment-protocol.md) · [Amendment](docs/amendment.md)

**When should a model combine one- and two-star reviews?** On 5,000 product samples from LeQua 2024 T3, neither grouping order had a demonstrated advantage above half a percentage point. Simply counting the most likely ratings gave the lowest average error among the five approaches tested.

| How to estimate the share | Mean absolute error in percentage points |
|---|---:|
| Count reviews whose most likely rating is one or two stars | **5.932** |
| Average each review’s probability of a low rating | 6.434 |
| Combine low ratings first, then adjust the shares | 9.607 |
| Adjust all five shares first, then add the two lowest | 9.750 |
| Train a separate binary model and adjust its estimates | 9.822 |

Each product contributes 200 reviews, including three-star ratings. The first four calculations use identical predictions. The study compares early and late grouping on each product. The mean error difference was −0.143 points, with a 95% paired interval of [−0.312, +0.027]. The [full results](docs/results.md) include counterexamples, overlap checks and uncertainty. Shared numerical representations limit claims of independence. This archival study does not establish a general winner.

## Try it locally

With Git, 64-bit Python 3.12 and PowerShell, run these commands from a checkout.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m lowstar demo example
```

Open `runs/example/report.html`. The built-in example runs offline and needs no downloaded reviews. To use your own probabilities, follow the [input guide](docs/reproduce.md#review-a-file). If actual ratings are available, count them directly. The tool does not read raw review text.

## Evidence and reuse

- [Study plan](docs/project-plan.md) · [Related work](docs/evidence-review.md) · [Mathematics](docs/methodology.md)
- [Tool design](docs/architecture.md) · [Checks](docs/verification-plan.md) · [Run record](docs/validation.md)
- [Aggregate results](results/summary.json) · [Data and attribution](docs/data.md) · [MIT software licence](LICENSE)

Version 1.0.0 · 15 December 2026. A second local installation reproduced the results. External replication remains open. The original design documents describe the planning stage.

Data credit: Esuli, Moreo Fernández and Sebastiani, [LeQua 2024 v3](https://zenodo.org/records/11661820), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The study adds the two lowest rating shares and reports derived aggregate statistics. Download the archives separately.
