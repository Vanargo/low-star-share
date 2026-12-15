"""Protocol gates and verification."""

from datetime import UTC, datetime
from zipfile import ZipFile

from .analysis import evaluate, predictions
from .inputs import DATA, ROOT, archive, digest, guard, identity, inventory, reference
from .record import check, directory, read, stage, write
from .report import report


def parent(folder, kind):
    names = [
        k
        for k, v in read(folder / "manifest.json")["parents"].items()
        if v["stage"] == kind
    ]
    guard(len(names) == 1, "missing or ambiguous parent")
    return directory(names[0])


def source(pred):
    return read(parent(pred, "fit") / "model.json")["empirical"]


def development(name, pred):
    with stage(name, "development", {pred: "predict"}) as (p, m):
        record = read(pred / "manifest.json")
        guard(
            record["arguments"]["role"] == "dev"
            and identity("train_dev") == record["inputs"]["train_dev"],
            "development inputs",
        )
        with ZipFile(archive("train_dev")) as z:
            truth = reference(z, "dev")
        s, d = evaluate(p, pred, "dev", truth, source(pred))
        report(p, s, d)
        print(s["contrasts"], flush=True)
        guard(d is not None, "unresolved primary development predictions")


def rules():
    return {
        f: digest(ROOT / "docs" / (f + ".md"))
        for f in [
            "experiment-protocol",
            "methodology",
            "data",
            "amendment",
            "verification-plan",
        ]
    }


def freeze(name, pred, dev, pairs, overlap):
    seal = DATA / (name + ".sha256")
    guard(not seal.exists(), "existing seal")
    with stage(
        name,
        "freeze",
        {pred: "predict", dev: "development", pairs: "pairs", overlap: "overlap"},
    ) as (p, m):
        guard(m["clean"], "commit program and protocol before freeze")
        rec = read(pred / "manifest.json")
        guard(rec["arguments"]["role"] == "test", "expected final predictions")
        devpred = parent(dev, "predict")
        guard(
            parent(pred, "fit") == parent(devpred, "fit")
            and parent(parent(pred, "fit"), "audit") == parent(overlap, "audit"),
            "mismatched model or audit",
        )
        guard(
            read(dev / "summary.json")["decision"] == "development only",
            "development failed",
        )
        for key, h in rec["inputs"].items():
            guard(identity(key) == h, "input changed")
        predictions(pred, "test")
        m["protocol"] = rules()
        m["inputs"] = rec["inputs"]
        m["unresolved"] = rec["unresolved"]
        write(
            p / "binding.json",
            dict(protocol=m["protocol"], inputs=m["inputs"], parents=m["parents"]),
        )
    value = digest(p / "manifest.json")
    with seal.open("x", encoding="ascii") as f:
        f.write(value + " " + datetime.now(UTC).isoformat() + "\n")
    seal.chmod(0o444)
    print("Frozen", value)


def score(name, frozen, previous=None):
    operation = "verify" if previous else "score"
    parents = {frozen: "freeze"}
    if previous:
        parents[previous] = "score"
    with stage(name, operation, parents) as (p, m):
        expected = (DATA / (frozen.name + ".sha256")).read_text().split()[0]
        record = check(frozen, "freeze", expected)
        guard(
            record["protocol"] == rules()
            and record["dependencies"] == m["dependencies"],
            "protocol or dependencies changed",
        )
        for key, h in record["inputs"].items():
            guard(identity(key) == h, "feature inputs changed")
        pred = parent(frozen, "predict")
        pairs = read(parent(frozen, "pairs") / "pairs.json")
        m["answer"] = identity("test_prevalences")
        m["freeze"] = expected
        if previous:
            prev = read(previous / "manifest.json")
            guard(
                prev["answer"] == m["answer"] and prev["freeze"] == expected,
                "run identity",
            )
        with ZipFile(archive("test_prevalences")) as z:
            inventory(z, "test_prevalences")
            truth = reference(z, "test")
        s, d = evaluate(p, pred, "test", truth, source(pred), pairs)
        report(p, s, d)
        print(s["decision"], s["contrasts"].get("E-L"))
        if previous:
            guard(
                s == read(previous / "summary.json")
                and digest(p / "errors.csv") == digest(previous / "errors.csv"),
                "recalculation mismatch",
            )
        if d is None:
            raise ArithmeticError("primary comparison blocked")
