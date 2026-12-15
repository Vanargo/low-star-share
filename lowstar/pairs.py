from collections import Counter, defaultdict
from hashlib import sha256
from zipfile import ZipFile

from .inputs import archive, batches
from .record import stage, write


def pairs(name):
    with stage(name, "pairs") as (p, m):
        seen = defaultdict(list)
        result = {}
        for role in ("training", "dev", "test"):
            by_pair = Counter()
            with ZipFile(archive("test" if role == "test" else "train_dev")) as z:
                for i, (x, y) in enumerate(batches(z, role)):
                    x[x == 0] = 0
                    unique = set(sha256(row).digest() for row in x)
                    for k in unique:
                        if k in seen:
                            for dest in seen[k]:
                                by_pair[f"{dest}/{role}-{i}"] += 1
                    if role != "test":
                        for k in unique:
                            seen[k].append(f"{role}-{i}")
            result[role] = dict(by_pair.most_common())
        print({k: (len(v), list(v.items())[:12]) for k, v in result.items()})
        write(p / "pairs.json", result)
