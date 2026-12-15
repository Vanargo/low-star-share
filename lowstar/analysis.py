"""Evaluate prespecified paired contrasts on products, never on pooled reviews."""

import csv
import json
import math
import subprocess
import sys
from collections import Counter

import numpy as np

from .inputs import DATA, N, guard
from .model import FIELDS, METHODS
from .record import write

UPSTREAM = "bb5f569a6fc127d122febb758b1abaf72b140a1c"


def evaluator():
    path = DATA / "organizers"

    def repo(*args):
        return subprocess.check_output(
            ["git", "-C", str(path), *args], text=True
        ).strip()

    guard(
        repo("rev-parse", "HEAD") == UPSTREAM
        and not repo("status", "--porcelain", "--untracked-files=no"),
        "check LeQua evaluator version",
    )
    sys.path.insert(0, str(path))
    try:
        from evaluate import absolute_error, normalized_match_distance

        return absolute_error, normalized_match_distance
    finally:
        sys.path.pop(0)


def predictions(path, role):
    n = N[role]
    result = {
        (v, m): np.full(n, np.nan) for v, methods in METHODS.items() for m in methods
    }
    seen = set()
    with (path / "predictions.csv").open(newline="") as f:
        reader = csv.DictReader(f)
        guard(reader.fieldnames == FIELDS, "prediction fields")
        for r in reader:
            i = int(r["product_id"])
            k = (r["variant"], r["method"])
            guard(
                0 <= i < n and r["n"] == "200" and k in result and (k, i) not in seen,
                "unexpected prediction row",
            )
            seen.add((k, i))
            if r["status"] == "ok":
                x = float(r["low_share"])
                guard(0 <= x <= 1 and not r["reason"], "invalid prediction")
                result[k][i] = x
            else:
                guard(
                    r["status"] == "unresolved" and r["reason"] and not r["low_share"],
                    "invalid failure record",
                )
    guard(len(seen) == n * len(result), "incomplete table")
    return result


def decide(a, b, margin=0.5):
    if a > margin:
        return "late"
    if b < -margin:
        return "early"
    if a >= -margin and b <= margin:
        return "within tolerance"
    return "inconclusive"


def paired(d, indices):
    return d[indices].mean(axis=1)


def intervals(columns, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    n = len(next(iter(columns.values())))
    draws = {k: [] for k in columns}
    for _ in range(200):
        idx = rng.integers(n, size=(100, n))
        for k, x in columns.items():
            draws[k].extend(paired(x, idx))
    return {
        k: np.quantile(v, [0.025, 0.975], method="linear").tolist()
        for k, v in draws.items()
    }


def describe(d):
    return dict(
        mean=float(d.mean()),
        sd=float(d.std(ddof=1)) if len(d) > 1 else None,
        positive=int((d > 0).sum()),
        negative=int((d < 0).sum()),
        zero=int((d == 0).sum()),
    )


def mechanism(truth, d, source):
    counts = np.rint(truth[:, :2] * 200).astype(int)
    low = counts.sum(1)
    delta = abs(counts[:, 0] / np.maximum(low, 1) - source[0] / sum(source[:2]))
    groups = {"none": low == 0}
    for minimum in [1, 10]:
        for j, mask in enumerate(
            [delta < 0.10, (delta >= 0.10) & (delta < 0.25), delta >= 0.25]
        ):
            groups[f"min{minimum}_bin{j}"] = (low >= minimum) & mask
    return {
        k: dict(n=int(v.sum()), mean=float(d[v].mean()) if v.any() else None)
        for k, v in groups.items()
    }


def evaluate(path, pred, role, truth, source, pairs=None):
    ae, nmd = evaluator()
    values = predictions(pred, role)
    t = truth[:, :2].sum(1)
    summary = {
        "products": len(t),
        "role": role,
        "evaluator": UPSTREAM,
        "methods": {},
        "contrasts": {},
        "decision": "blocked",
        "original_T3": {},
    }
    errors = {}
    with (
        (pred / "predictions.csv").open(newline="") as inp,
        (path / "errors.csv").open("w", newline="") as out,
    ):
        writer = csv.writer(out)
        writer.writerow(FIELDS + ["true_share", "signed_points", "absolute_points"])
        for r in csv.DictReader(inp):
            actual = t[int(r["product_id"])]
            signed = 100 * (float(r["low_share"]) - actual) if r["low_share"] else None
            writer.writerow(
                [
                    *r.values(),
                    actual,
                    signed,
                    abs(signed) if signed is not None else None,
                ]
            )
    for (v, key), p in values.items():
        name = key if v == "primary" else v + "_" + key
        signed = 100 * (p - t)
        e = np.abs(signed)
        valid = np.isfinite(p)
        if valid.any():
            ext = 100 * ae(
                np.column_stack((t, 1 - t))[valid], np.column_stack((p, 1 - p))[valid]
            )
            guard(np.max(abs(ext - e[valid])) <= 1e-9, "external AE disagreement")
        info = {"unresolved": int((~valid).sum())}
        summary["methods"][name] = info
        if valid.all():
            errors[name] = e
            info.update(
                mean=float(e.mean()),
                median=float(np.median(e)),
                p90=float(np.quantile(e, 0.9)),
                bias=float(signed.mean()),
            )
    five = {"PCC": [], "L": []}
    retries = Counter()
    with (pred / "details.jsonl").open() as f:
        for i, line in enumerate(f):
            log = json.loads(line)
            guard(
                log["id"] == i
                and log["primary"]["scores"] == log["empirical"]["scores"],
                "score or ID mismatch",
            )
            for k in five:
                five[k].append(log["primary"][k + "5"])
            for k in ["E", "L"]:
                if len(log["primary"][k]["attempts"]) > 1:
                    retries[k] += 1
    summary["retries"] = dict(retries)
    for k, data in five.items():
        if k not in errors:
            continue
        p = np.array(data)
        guard(
            p.shape == truth.shape
            and np.max(abs(p[:, :2].sum(1) - values["primary", k])) < 1e-10,
            "distribution mismatch",
        )
        own = np.abs(np.cumsum(truth - p, axis=1)[:, :4]).mean()
        guard(abs(own - nmd(truth, p)) < 1e-10, "external T3 disagreement")
        summary["original_T3"][k] = float(own)
    contrasts = [("E", "L"), ("PCC", "E"), ("PCC", "L")] + [
        (v + "_E", v + "_L") for v in ("weak", "strong", "empirical")
    ]
    columns = {
        a + "-" + b: errors[a] - errors[b]
        for a, b in contrasts
        if a in errors and b in errors
    }
    for k, d in columns.items():
        summary["contrasts"][k] = describe(d)
    if "E-L" in columns:
        d = columns["E-L"]
        with (path / "errors.csv").open(newline="") as f:
            independent = {k: {} for k in ("E", "L")}
            for row in csv.DictReader(f):
                if row["variant"] == "primary" and row["method"] in independent:
                    independent[row["method"]][int(row["product_id"])] = float(
                        row["absolute_points"]
                    )
        other = math.fsum(
            independent["E"][i] - independent["L"][i] for i in range(len(t))
        ) / len(t)
        guard(abs(d.mean() - other) < 1e-10, "exported mean mismatch")
        summary["mechanism"] = mechanism(truth, d, source)
        summary["extremes"] = {
            str(int(i)): float(d[i]) for i in (d.argmin(), d.argmax())
        }
        if role == "dev":
            summary.update(
                decision="development only",
                planned_half_width=float(1.96 * d.std(ddof=1) / math.sqrt(5000)),
            )
        else:
            matches = {}
            for label, prefix, count in [
                ("training", ("training-",), 4983),
                ("either", ("training-", "dev-"), 4857),
            ]:
                drop = {
                    int(k.split("/test-")[1])
                    for k in pairs["test"]
                    if k.startswith(prefix)
                }
                subset = np.delete(d, sorted(drop))
                guard(len(subset) == count, "unexpected overlap count")
                matches[label] = dict(
                    n=count,
                    mean=float(subset.mean()),
                    change=float(subset.mean() - d.mean()),
                )
            summary["excluding_matches"] = matches
            for seed in [20261214, 20261215]:
                for k, ci in intervals(columns, seed).items():
                    summary["contrasts"][k][str(seed)] = ci
            main = summary["contrasts"]["E-L"]
            a, b = main["20261214"]
            summary["zero_inside"] = a <= 0 <= b
            summary["margins"] = {str(m): decide(a, b, m) for m in [0, 0.5, 1]}
            summary["decision"] = (
                decide(a, b)
                if decide(a, b) == decide(*main["20261215"])
                else "unstable"
            )
    write(path / "summary.json", summary)
    return summary, columns.get("E-L")
