import csv
import warnings
from io import BytesIO
from zipfile import ZipFile

import numpy as np
import pytest
from sklearn.exceptions import ConvergenceWarning

from lowstar import analysis, inputs, model, record
from lowstar.core import demo, estimates
from lowstar.inputs import IntegrityError
from lowstar.record import directory


def test_md5(tmp_path, monkeypatch):
    monkeypatch.setattr(inputs, "DATA", tmp_path)
    monkeypatch.setattr(inputs, "FILES", {"bad": (1, "wrong")})
    inputs.archive("bad").write_bytes(b"x")
    with pytest.raises(IntegrityError, match="MD5"):
        inputs.identity("bad")


def test_map(monkeypatch):
    monkeypatch.setattr(inputs, "N", {"dev": 0, "training": 0})
    with ZipFile(BytesIO(), "w") as z:
        for name in [
            "label_map",
            "training_prevalences",
            "dev_prevalences",
            "dummy_dev_predictions",
        ]:
            z.writestr(inputs.PREFIX + name + ".txt", "2 stars,0")
        with pytest.raises(ValueError, match="label map"):
            inputs.inventory(z, "train_dev")


def test_access(tmp_path, monkeypatch):
    # Same training members in archives with absent or altered dev labels.
    monkeypatch.setattr(inputs, "DATA", tmp_path)
    monkeypatch.setattr(inputs, "N", {"training": 1})
    monkeypatch.setattr(record, "ROOT", tmp_path)
    monkeypatch.setattr(record, "git", lambda *a: "stub")
    (tmp_path / "requirements.txt").touch()
    monkeypatch.setattr(model, "identity", lambda key: "fixture")
    raw = (
        "label,"
        + inputs.HEADER
        + "\n"
        + "".join(str(i % 5) + ",0" * 256 + "\n" for i in range(200))
    )
    real = ZipFile.read
    names = []

    def track(self, name, *args, **kwargs):
        names.append(name)
        return real(self, name, *args, **kwargs)

    monkeypatch.setattr(ZipFile, "read", track)
    with record.stage("a", "audit") as (p, m):
        record.write(p / "audit.json", {"inputs": {"train_dev": "fixture"}})
    for name in ("without", "altered"):
        with ZipFile(inputs.archive("train_dev"), "w") as z:
            z.writestr(inputs.PREFIX + "training_samples/0.txt", raw)
            if name == "altered":
                z.writestr(inputs.PREFIX + "dev_prevalences.txt", "corrupt")
        model.fit(name, p)
    assert names == [inputs.PREFIX + "training_samples/0.txt"] * 2
    assert record.read(directory("without") / "model.json") == record.read(
        directory("altered") / "model.json"
    )


def test_convergence_warning(monkeypatch):
    def fail(*args):
        warnings.warn("stop", ConvergenceWarning)

    monkeypatch.setattr(model.LogisticRegression, "fit", fail)
    with pytest.raises(ConvergenceWarning):
        model.train(np.eye(5), np.arange(5))


def test_unresolved(tmp_path, monkeypatch):
    monkeypatch.setitem(analysis.N, "test", 1)
    target = tmp_path / "predictions.csv"
    with target.open("w", newline="") as out:
        w = csv.writer(out)
        w.writerow(model.FIELDS)
        for k, methods in model.METHODS.items():
            for method in methods:
                w.writerow([0, 200, method, k, None, "unresolved", "rank"])
    pred = analysis.predictions(tmp_path, "test")
    assert np.isnan(pred["primary", "E"][0])
    with target.open("a", newline="") as out:
        csv.writer(out).writerow([0, 200, "E", "primary", 1, "ok", ""])
    with pytest.raises(IntegrityError):
        analysis.predictions(tmp_path, "test")


def test_nonuniform_permutation():
    x, s = demo()
    s = np.array([0.1, 0.3, 0.2, 0.25, 0.15])
    order = [1, 0, 3, 4, 2]
    assert estimates(x, s, True)[0] == pytest.approx(
        estimates(x[:, order], s[order], True)[0], abs=1e-5
    )
