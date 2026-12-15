"""Recheck each primary mean from raw reference columns and exported predictions."""

import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    published = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))
    with ZipFile(ROOT / "data/T3.test_prevalences.zip") as z:
        rows = csv.reader(
            z.read("T3/public/test_prevalences.txt").decode().splitlines()
        )
        next(rows)
        reference = {int(i): Decimal(a) + Decimal(b) for i, a, b, *rest in rows}
    errors = defaultdict(dict)
    with args.predictions.open(newline="") as f:
        for row in csv.DictReader(f):
            if row["variant"] != "primary":
                continue
            i = int(row["product_id"])
            method = row["method"]
            if i in errors[method]:
                raise ValueError("duplicate product")
            errors[method][i] = 100 * abs(Decimal(row["low_share"]) - reference[i])
    if set(errors) != {"CC", "PCC", "B", "E", "L"}:
        raise ValueError("methods")
    for method, observations in errors.items():
        if set(observations) != set(range(5000)):
            raise ValueError("incomplete")
        value = mean(observations.values())
        print(method, value)
        if abs(float(value) - published["methods"][method]["mean"]) > 0.002:
            raise ValueError(method)
    diff = [errors["E"][i] - errors["L"][i] for i in range(5000)]
    print("E-L", mean(diff))
    if abs(float(mean(diff)) - published["contrasts"]["E-L"]["mean"]) > 0.002:
        raise ValueError("E-L")
    print(
        "Absolute differences under 0.00001 points",
        sum(abs(x) < Decimal("0.00001") for x in diff),
    )


if __name__ == "__main__":
    main()
