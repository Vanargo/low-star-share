"""Stage metadata. Never reuse an output folder."""

import datetime
import json
import platform
import re
import subprocess
import sys
import time
from contextlib import contextmanager

import psutil
from threadpoolctl import threadpool_info

from .core import require
from .inputs import ROOT, digest, guard


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def write(p, x):
    p.write_text(
        json.dumps(x, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def directory(name):
    require(
        bool(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", name)),
        "use a simple unused run name",
    )
    return ROOT / "runs" / name


def outputs(path):
    return {
        p.name: digest(p)
        for p in sorted(path.iterdir())
        if p.is_file() and p.name not in ("manifest.json", "incomplete")
    }


def check(path, stage, expected=None):
    f = path / "manifest.json"
    guard(f.exists() and not (path / "incomplete").exists(), "incomplete " + path.name)
    if expected:
        guard(digest(f) == expected, "manifest changed: " + path.name)
    m = read(f)
    guard(
        m["stage"] == stage
        and m["status"] == "complete"
        and outputs(path) == m["outputs"],
        "stage or contents changed: " + path.name,
    )
    for name, item in m["parents"].items():
        check(directory(name), item["stage"], item["digest"])
    return m


@contextmanager
def stage(name, op, parents=None, **arguments):
    path = directory(name)
    path.mkdir(parents=True, exist_ok=False)
    marker = path / "incomplete"
    marker.touch()
    start = time.perf_counter()
    meta = dict(
        schema=1,
        stage=op,
        arguments=arguments,
        utc=datetime.datetime.now(datetime.UTC).isoformat(),
        revision=git("rev-parse", "HEAD"),
        clean=not git("status", "--porcelain"),
        parents={},
        python=sys.version,
        os=platform.platform(),
        cpu=platform.processor(),
        libraries=threadpool_info(),
        dependencies=digest(ROOT / "requirements.txt"),
    )
    try:
        for folder, kind in (parents or {}).items():
            check(folder, kind)
            meta["parents"][folder.name] = dict(
                stage=kind, digest=digest(folder / "manifest.json")
            )
        yield path, meta
        mem = psutil.Process().memory_info()
        meta.update(
            status="complete",
            outputs=outputs(path),
            seconds=time.perf_counter() - start,
            peak_bytes=getattr(mem, "peak_wset", mem.rss),
        )
        write(path / "manifest.json", meta)
        marker.unlink()
        print(
            name,
            round(meta["seconds"], 2),
            "s",
            meta["peak_bytes"],
            "bytes",
            flush=True,
        )
    except Exception as exc:
        marker.write_text(str(exc), encoding="utf-8")
        raise
