# Reproduce Low Star Share

Use a Git checkout, 64-bit Python 3.12 and PowerShell. Commands run from the project root. Git and a clean checkout are required to freeze the study. Use a fresh name for each output folder. Data, environments and run records stay local. The software never uploads scores or fetches data automatically.

## Install and try the example

```powershell
git clone https://github.com/Vanargo/low-star-share.git
Set-Location low-star-share
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install --only-binary=:all: -r requirements.txt
& $py -m pip check
& $py -m lowstar demo example
& $py -m lowstar review small examples/scores.csv examples/source.csv --confirm
```

Open `runs/example/report.html`. The built-in 40-review example should give about 33.69% early, 40% late, 36.25% by averaging and 37.5% by counting. It has no true ratings. The second command reads [six synthetic rows](../examples/scores.csv) and [one training mean](../examples/source.csv). Its mean probability is 44.33%. The warning about sample size is expected.

### Review a file

Replace both example paths with your own UTF-8 CSV paths. Use the same headers and five strictly positive probabilities per row, in ascending star order. Each row must sum to one within 0.0000000001. The source row is the average prediction over the training data. Use `--confirm` only if both files come from the same model with matching columns and scaling. Numeric checks alone cannot confirm this. Use anonymous IDs, unique per product/review pair. Treat CSV values as data when importing to a spreadsheet. Keep the local output private.

The report shows up to 50 products. The CSV contains all rows. A blank estimate with an unresolved status means the calculation failed its checks. The user mode cannot rank accuracy without true ratings. If the ratings are known, count them directly.

## Repeat the archive study

The example above needs no archives. For the study, obtain the [T3 files from Zenodo release 3](https://zenodo.org/records/11661820) and the original evaluation software. The evaluator is loaded from a local checkout at a specific revision. Keep it unmodified. Download only the two feature archives at this point. Use the links in [data.md](data.md) to download manually if necessary. Leave the ZIPs intact.

```powershell
New-Item -ItemType Directory -Force data
git clone https://github.com/HLT-ISTI/LeQua2024_scripts.git data/organizers
git -C data/organizers checkout --detach bb5f569a6fc127d122febb758b1abaf72b140a1c
$base = 'https://zenodo.org/records/11661820/files'
curl.exe -fSL --retry 3 "$base/T3.train_dev.zip?download=1" -o data/T3.train_dev.zip
curl.exe -fSL --retry 3 "$base/T3.test.zip?download=1" -o data/T3.test.zip
& $py -m pytest -q
& $py -m lowstar audit inventory
& $py -m lowstar overlap matches inventory
& $py -m lowstar pairs shared
```

Stop on any nonzero exit code. Check `runs/inventory/audit.json` and `runs/matches/overlap.json` against the [amendment](amendment.md) before proceeding. Inspect the pair counts in `runs/shared/pairs.json`. The input check enforces the published MD5 values and sizes. The SHA-256 digests in the run records identify local inputs. Never replace a failed stage in place.

```powershell
& $py -m lowstar fit model inventory
& $py -m lowstar predict pilot model dev
& $py -m lowstar development diagnostic pilot
& $py -m lowstar predict final model test
& $py -m lowstar freeze locked final diagnostic shared matches
```

Check that the prediction table has 55,000 data rows and the frozen record has no unresolved primary cases. Preserve the digest in `data/locked.sha256` separately. The score command checks the saved digest, the earlier files and the study documents. This protects against accidental changes. A local digest cannot establish independent blinding. Only now fetch the reference shares.

```powershell
curl.exe -fSL --retry 3 "$base/T3.test_prevalences.zip?download=1" -o data/T3.test_prevalences.zip
& $py -m lowstar score results locked
& $py -m lowstar verify recheck locked results
```

Open `runs/results/report.html`. Compare `runs/results/summary.json` with the [published summary](../results/summary.json). The entry `contrasts → E-L → mean` is the primary difference in percentage points. Recalculate it by selecting the primary rows of `errors.csv`, matching E and L by product ID, subtracting their absolute errors and averaging the 5,000 differences. The original five-star T3 measure has different units and purpose. Run a second calculation with decimal arithmetic using `& $py check_means.py runs/final/predictions.csv`. This script reads the published reference ZIP, so use it only after scoring.

The study uses one numerical thread. The classifier uses [alpha = 1/C](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) and L1 ratio zero. "weak" means C=10, "strong" means C=0.1 and "empirical" uses training label frequencies. See the [design](experiment-protocol.md), [amendment](amendment.md) and [checks](verification-plan.md) for all settings and tolerances.

## Troubleshooting

| Exit | What to check |
|---|---|
| 0 | Completed, including a valid inconclusive result. |
| 2 | Correct the input, e.g. duplicate review ID, invalid probability sum or existing output name. |
| 3 | Check file digests, evaluator revision and the sequence of runs. A changed input requires fresh downstream runs. |
| 4 | Inspect numerical failures or available resources. |
| Other | Unexpected failure. Keep the incomplete directory and traceback for diagnosis. |

Paths under `runs/` resolve relative to the installed source tree. User input paths resolve from the shell directory. To repeat from a clean installation, use a second checkout or a separate environment with new run names. Reusing the same archive checks repeatability only. It adds no independent products.
