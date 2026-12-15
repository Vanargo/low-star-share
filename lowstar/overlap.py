"""Investigate feature matches without interpreting them as review IDs."""

from collections import Counter, defaultdict
from hashlib import sha256
from zipfile import ZipFile

from .inputs import archive, batches, guard, identity
from .record import read, stage, write


def overlap(name, audit):
    with stage(name, "overlap", {audit: "audit"}) as (p, m):
        hashes = read(audit / "audit.json")["inputs"]
        training = defaultdict(set)
        result = {}
        for role in ("training", "dev", "test"):
            key = "test" if role == "test" else "train_dev"
            guard(identity(key) == hashes[key], "changed " + key)
            hits = Counter()
            counts = []
            with ZipFile(archive(key)) as z:
                for x, y in batches(z, role):
                    x[x == 0] = 0
                    h = [sha256(row).digest() for row in x.astype("<f8", copy=False)]
                    if role == "training":
                        for k, label in zip(h, y):
                            training[k].add(int(label))
                    else:
                        hits.update(k for k in h if k in training)
                        counts.append(sum(k in training for k in h))
            if role != "training":
                result[role] = {
                    "rows_matching_training": sum(counts),
                    "products_affected": sum(v > 0 for v in counts),
                    "max_matching_rows_per_product": max(counts),
                    "distinct_shared": len(hits),
                    "distinct_with_multiple_training_labels": sum(
                        len(training[k]) > 1 for k in hits
                    ),
                    "most_frequent_match": max(hits.values(), default=0),
                }
        write(p / "overlap.json", result)
        print(result)
