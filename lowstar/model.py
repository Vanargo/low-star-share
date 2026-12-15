"""Train only on labelled files and predict from numeric arrays."""

import csv
import hashlib
import json
import warnings
from collections import Counter
from zipfile import ZipFile

import numpy as np
from scipy.special import expit, softmax
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from .core import estimates
from .inputs import N, archive, batches, guard, identity
from .record import read, stage, write

SETTINGS = {"primary": 1.0, "weak": 10.0, "strong": 0.1, "binary": 1.0}
FIELDS = ["product_id", "n", "method", "variant", "low_share", "status", "reason"]
METHODS = {
    "primary": ["CC", "PCC", "E", "L", "B"],
    "weak": ["E", "L"],
    "strong": ["E", "L"],
    "empirical": ["E", "L"],
}


def train(x, y):
    norm = StandardScaler()
    features = norm.fit_transform(x)
    model = {
        "mean": norm.mean_.tolist(),
        "scale": norm.scale_.tolist(),
        "empirical": (np.bincount(y, minlength=5) / len(y)).tolist(),
    }
    for key, c in SETTINGS.items():
        binary = key == "binary"
        labels = (y >= 2).astype(int) if binary else y
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            # alpha = 1 / C in scikit-learn 1.10
            clf = LogisticRegression(
                alpha=1 / c, l1_ratio=0.0, solver="lbfgs", tol=1e-8, max_iter=5000
            ).fit(features, labels)
        classes = list(range(2 if binary else 5))
        guard(clf.classes_.tolist() == classes, "class order")
        probs = clf.predict_proba(features)
        model[key] = dict(
            C=c,
            classes=classes,
            weights=clf.coef_.tolist(),
            intercept=clf.intercept_.tolist(),
            source=probs.mean(0).tolist(),
            iterations=clf.n_iter_.tolist(),
        )
        guard(
            np.allclose(scores(model, key, x), probs, rtol=0, atol=1e-12),
            "probability order or reconstruction",
        )
    return model


def scores(model, key, x):
    fit = model[key]
    binary = key == "binary"
    guard(fit["classes"] == list(range(2 if binary else 5)), "unexpected class order")
    logits = ((x - model["mean"]) / model["scale"]) @ np.array(fit["weights"]).T + fit[
        "intercept"
    ]
    if binary:
        return np.column_stack((expit(-logits[:, 0]), expit(logits[:, 0])))
    return softmax(logits, axis=1)


def fit(name, audit):
    with stage(name, "fit", {audit: "audit"}) as (path, m):
        data = read(audit / "audit.json")
        guard(
            identity("train_dev") == data["inputs"]["train_dev"],
            "training input changed",
        )
        m.update(inputs=data["inputs"], access=["training_samples"], settings=SETTINGS)
        with ZipFile(archive("train_dev")) as z:
            xs, ys = zip(*batches(z, "training"))
        model = train(np.vstack(xs), np.concatenate(ys))
        write(path / "model.json", model)
        print({k: model[k]["iterations"] for k in SETTINGS})


def rows(i, n, variant, values, info):
    for method, value in values.items():
        if method not in METHODS[variant]:
            continue
        reason = info.get(method, {}).get("reason", "")
        yield [
            i,
            n,
            method,
            variant,
            value,
            "ok" if value is not None else "unresolved",
            reason,
        ]


def predict(name, fit_path, role):
    key = {"dev": "train_dev", "test": "test"}[role]
    with stage(name, "predict", {fit_path: "fit"}, role=role) as (path, m):
        m["inputs"] = read(fit_path / "manifest.json")["inputs"]
        guard(identity(key) == m["inputs"][key], role + " input changed")
        m["access"] = [role + "_samples"]
        model = read(fit_path / "model.json")
        failed = Counter()
        with (
            ZipFile(archive(key)) as z,
            (path / "predictions.csv").open("w", newline="") as out,
            (path / "details.jsonl").open("w") as log,
        ):
            writer = csv.writer(out)
            writer.writerow(FIELDS)
            for i, (x, _) in enumerate(batches(z, role)):
                detail = {"id": i}
                for variant in ["primary", "weak", "strong", "empirical", "binary"]:
                    base = "primary" if variant == "empirical" else variant
                    r = scores(model, base, x)
                    source = (
                        model["empirical"]
                        if variant == "empirical"
                        else model[base]["source"]
                    )
                    values, info = estimates(r, source)
                    info["scores"] = hashlib.sha256(r.tobytes()).hexdigest()
                    detail[variant] = info
                    v = "primary" if variant == "binary" else variant
                    for row in rows(i, len(x), v, values, info):
                        if row[4] is None:
                            failed[f"{v}/{row[2]}/{row[-1]}"] += 1
                        writer.writerow(row)
                log.write(json.dumps(detail, allow_nan=False) + "\n")
                if (i + 1) % 500 == 0:
                    print(role, i + 1, dict(failed), flush=True)
        guard(i + 1 == N[role], "missing products")
        m.update(unresolved=failed, products=i + 1)
