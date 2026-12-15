import io
from zipfile import ZipFile

import numpy as np
import pytest

from lowstar.core import demo, estimates, group, objective
from lowstar.inputs import HEADER, IntegrityError, inventory, sample, table
from lowstar.model import scores, train


def test_demo():
    r, s = demo()
    v, d = estimates(r, s, True)
    assert v["CC"] == 0.375 and v["PCC"] == 0.3625
    assert abs(v["E"] - 0.3368973567) < 1e-5 and abs(v["L"] - 0.4) < 1e-5
    assert (
        d["L"]["attempts"][-1]["solutions"][0]["likelihood"]
        >= d["E"]["attempts"][-1]["solutions"][0]["likelihood"] - 1e-7
    )
    for other in (r[::-1], np.tile(r, (2, 1)), r[:, [1, 0, 3, 2, 4]]):
        assert estimates(other, s, True)[0] == pytest.approx(v, abs=1e-5)


def test_controls():
    r = np.eye(5)[[0, 1, 1, 2, 3, 4]]
    s = np.full(5, 0.2)
    for source in [s, r.mean(0)]:
        v, _ = estimates(r, source, True)
        assert v["E"] == pytest.approx(0.5, abs=1e-5)
        assert v["L"] == pytest.approx(0.5, abs=1e-5)
        assert abs(group(r.mean(0))[0] - group(r).mean(0)[0]) < 1e-12
    v, _ = estimates(np.tile(s, (6, 1)), s)
    assert v["E"] is v["L"] is None
    assert estimates([s], s)[0]["CC"] == 1
    assert estimates([[0.8, 0.2]], [0.5, 0.5])[0]["B"] == pytest.approx(1, abs=1e-12)
    for x, t in [
        ([], s),
        (r, s),
        (r + 1, s),
        ([s], [0, 0.4, 0.2, 0.2, 0.2]),
        ([[0.1] * 5], s),
    ]:
        with pytest.raises(ValueError):
            estimates(x, t)
    a = r / s
    direction = np.array([1, -1, 0, 0, 0])
    diff = (
        objective(a, s + direction * 1e-6)[0] - objective(a, s - direction * 1e-6)[0]
    ) / 2e-6
    assert abs(diff - objective(a, s)[1] @ direction) < 1e-6


def test_files():
    head = b"id,0,1,2,3,4\n"
    one = b"1,1,0,0,0,0\n"
    zero = b"0,0,0,1,0,0\n"
    assert table(head + one + zero, 2, "test")[0, 2] == 1
    for body in (
        one,
        one + one,
        one + zero.replace(b"1", b".1"),
        one + zero.replace(b"1", b"nan"),
    ):
        with pytest.raises(ValueError):
            table(head + body, 2, "test")
    raw = ("label," + HEADER + "\n" + ("2" + ",0" * 256 + "\n") * 200).encode()
    assert sample(raw, True)[1].sum() == 400
    for bad in [
        raw[:-4],
        raw.replace(b",0,1,", b",1,0,"),
        raw.replace(b"\n2,", b"\n5,"),
        raw.replace(b"\n2,0,", b"\n2,nan,"),
    ]:
        with pytest.raises(ValueError):
            sample(bad, True)
    with ZipFile(io.BytesIO(), "w") as z:
        z.writestr("a", "")
        with pytest.warns(UserWarning):
            z.writestr("a", "")
        with pytest.raises(ValueError, match="duplicate"):
            inventory(z, "test")


def test_training():
    rng = np.random.default_rng(42)
    x = rng.normal(size=(100, 4))
    y = np.arange(100) % 5
    model = train(x, y)
    assert model == train(x, y)
    model["binary"]["classes"].reverse()
    with pytest.raises(IntegrityError):
        scores(model, "binary", x)
