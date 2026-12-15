"""Read the pinned Zenodo T3 archives, without extraction."""

import hashlib
import io
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from .core import require

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PREFIX = "T3/public/"
N = {"training": 100, "dev": 1000, "test": 5000}
FILES = {
    "train_dev": (189109215, "e64774c6cfddedc2f2d37f511d70243f"),
    "test": (860828927, "b2a9cf127d837d0f12e977fde8b24db4"),
    "test_prevalences": (46796, "e3d802a3472e61b875f89a3c34f752ab"),
}
HEADER = ",".join(map(str, range(256)))
LABELS = ["name,label", "1 star,0", "2 stars,1", "3 stars,2", "4 stars,3", "5 stars,4"]


class IntegrityError(Exception):
    pass


def guard(ok, reason):
    if not ok:
        raise IntegrityError(reason)


def digest(file, algorithm="sha256"):
    with open(file, "rb") as f:
        return hashlib.file_digest(f, algorithm).hexdigest()


def archive(key):
    return DATA / f"T3.{key}.zip"


def identity(key):
    p = archive(key)
    size, md5 = FILES[key]
    guard(
        p.stat().st_size == size and digest(p, "md5") == md5,
        f"{key}: release size or MD5 mismatch",
    )
    return digest(p)


def inventory(z, key):
    roles = {
        "train_dev": ["training", "dev"],
        "test": ["test"],
        "test_prevalences": [],
    }[key]
    expected = {f"{role}_samples/{i}.txt" for role in roles for i in range(N[role])}
    expected.update(
        {
            "train_dev": [
                "training_prevalences.txt",
                "dev_prevalences.txt",
                "label_map.txt",
                "dummy_dev_predictions.txt",
            ],
            "test": ["dummy_test_predictions.txt"],
            "test_prevalences": ["test_prevalences.txt"],
        }[key]
    )
    names = z.namelist()
    require(len(names) == len(set(names)), key + ": duplicate archive path")
    require(
        {n for n in names if not n.endswith("/")} == {PREFIX + n for n in expected},
        key + ": unexpected or missing archive members",
    )
    if key == "train_dev":
        require(
            z.read(PREFIX + "label_map.txt").decode().splitlines() == LABELS,
            "training: label map",
        )
    for role in roles:
        if role != "training":
            table(
                z.read(PREFIX + f"dummy_{role}_predictions.txt"),
                N[role],
                role + " dummy",
            )


def table(raw, n, name):
    lines = raw.decode().splitlines()
    require(
        len(lines) == n + 1 and lines[0] == "id,0,1,2,3,4",
        name + ": reference header or size",
    )
    found = {}
    for line in lines[1:]:
        key, *values = line.split(",")
        require(
            key.isdigit()
            and int(key) not in found
            and int(key) < n
            and len(values) == 5,
            name + ": invalid or duplicate ID or width",
        )
        p = np.array(values, float)
        counts = np.rint(p * 200)
        require(
            np.all((p >= 0) & (p <= 1))
            and abs(p.sum() - 1) <= 1e-6
            and np.max(abs(p - counts / 200)) <= 1e-6
            and counts.sum() == 200,
            name + ": invalid shares at " + key,
        )
        found[int(key)] = counts / 200
    return np.array([found[i] for i in range(n)])


def reference(z, role):
    return table(z.read(PREFIX + role + "_prevalences.txt"), N[role], role)


def sample(raw, training):
    header, body = raw.split(b"\n", 1)
    require(
        header.decode().strip() == ("label," if training else "") + HEADER,
        "feature header",
    )
    a = np.loadtxt(io.BytesIO(body), delimiter=",", comments=None)
    require(
        a.shape == (200, 256 + training) and np.isfinite(a).all(),
        "feature count or nonfinite value",
    )
    if not training:
        return a, None
    require(np.isin(a[:, 0], range(5)).all(), "unexpected training label")
    return np.ascontiguousarray(a[:, 1:]), a[:, 0].astype(int)


def batches(z, role):
    for i in range(N[role]):
        name = PREFIX + f"{role}_samples/{i}.txt"
        try:
            yield sample(z.read(name), role == "training")
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc


def audit():
    seen = {}
    groups = set()
    stats = {}
    hashes = {}
    for key, roles in [("train_dev", ["training", "dev"]), ("test", ["test"])]:
        hashes[key] = identity(key)
        with ZipFile(archive(key)) as z:
            inventory(z, key)
            for bit, role in [(1 << list(N).index(role), role) for role in roles]:
                ref = reference(z, role) if role != "test" else None
                within = 0
                shared = Counter()
                for i, (x, y) in enumerate(batches(z, role)):
                    if y is not None:
                        require(
                            np.array_equal(np.bincount(y, minlength=5) / 200, ref[i]),
                            f"training {i}: counts",
                        )
                    x[x == 0] = 0.0
                    fingerprints = sorted(
                        hashlib.sha256(row).digest()
                        for row in x.astype("<f8", copy=False)
                    )
                    group = hashlib.sha256(b"".join(fingerprints)).digest()
                    guard(group not in groups, f"{role} {i}: duplicate batch")
                    groups.add(group)
                    for h in fingerprints:
                        mask = seen.get(h, 0)
                        if mask & bit:
                            within += 1
                        else:
                            for j, other in enumerate(N):
                                if mask & (1 << j):
                                    shared[other] += 1
                        seen[h] = mask | bit
                stats[role] = dict(
                    products=i + 1,
                    rows=200 * (i + 1),
                    repeated_rows=within,
                    shared_unique=dict(shared),
                )
                print(role, stats[role], flush=True)
    return dict(inputs=hashes, labels=LABELS, roles=stats, unique_vectors=len(seen))
