from itertools import product

import numpy as np
import pytest

import lowstar.record as rec
from lowstar.analysis import decide, evaluator, paired
from lowstar.inputs import IntegrityError
from lowstar.record import check, stage
from lowstar.report import review


def test_paired():
    draws = paired(np.array([-1, 0, 4]), np.array(list(product(range(3), repeat=3))))
    assert draws.mean() == 1 and min(draws) == -1 and max(draws) == 4
    assert sum(draws == 4) == sum(draws == -1) == 1
    assert decide(0.5, 0.8) == "inconclusive"
    assert decide(-0.5, 0.5) == "within tolerance"
    assert decide(0.51, 0.8) == "late"
    assert decide(-1, -0.51) == "early"
    assert decide(-1, -0.5) == "inconclusive"


def test_official():
    ae, nmd = evaluator()
    x = np.array([0.1, 0.9])
    assert abs(ae(x, x[::-1]) - 0.8) < 1e-12
    assert nmd(np.eye(5)[0], np.eye(5)[4]) == 1


@pytest.fixture
def local(tmp_path, monkeypatch):
    (tmp_path / "requirements.txt").touch()
    monkeypatch.setattr(rec, "ROOT", tmp_path)
    monkeypatch.setattr(rec, "git", lambda *a: "stub")
    return tmp_path


def test_integrity(local):
    with stage("one", "test") as (p, m):
        (p / "predictions.csv").write_text("0.3")
    check(p, "test")
    (p / "predictions.csv").write_text("0.4")
    with pytest.raises(IntegrityError):
        check(p, "test")
    with pytest.raises(FileExistsError):
        review("one")
    with pytest.raises(ValueError):
        with stage("two", "test") as (p, m):
            raise ValueError("aborted")
    with pytest.raises(IntegrityError):
        check(p, "test")


def test_review(local):
    a = local / "a"
    b = local / "b"
    h = "p1,p2,p3,p4,p5\n"
    x = ".2,.2,.2,.2,.2\n"
    b.write_text(h + x)
    data = "product_id,review_id," + h + "<b>,1," + x + "A,1," + x + "<b>,2," + x
    a.write_text(data)
    review("valid", a, b, True)
    p = rec.directory("valid")
    assert "&lt;b&gt;" in (p / "report.html").read_text(encoding="utf-8")
    assert "<b>,2" in (p / "predictions.csv").read_text()
    for i, bad in enumerate(
        [
            data + "A,1," + x,
            data.replace(".2", "0"),
            data.replace("p2", "x"),
            data + ",",
        ]
    ):
        a.write_text(bad)
        with pytest.raises(ValueError):
            review("bad" + str(i), a, b, True)
