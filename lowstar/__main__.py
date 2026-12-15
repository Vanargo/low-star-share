"""Run from the repository root with python -m lowstar."""

import os

for key in [
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
]:
    os.environ[key] = "1"

import argparse
import csv
import subprocess
import sys
from zipfile import BadZipFile

from sklearn.exceptions import ConvergenceWarning

from .flow import development, freeze, score
from .inputs import IntegrityError, audit
from .model import fit, predict
from .overlap import overlap
from .pairs import pairs
from .record import directory, stage, write
from .report import review


def run():
    parser = argparse.ArgumentParser(description="Low Star Share | local analysis")
    commands = parser.add_subparsers(dest="op", required=True)
    spec = {
        "demo": "",
        "review": "scores source",
        "audit": "",
        "overlap": "audit",
        "pairs": "",
        "fit": "audit",
        "predict": "fit role",
        "development": "prediction",
        "freeze": "prediction development pairs overlap",
        "score": "freeze",
        "verify": "freeze score",
    }
    for key, fields in spec.items():
        cmd = commands.add_parser(key)
        cmd.add_argument("name", help="unused name under runs/")
        for f in fields.split():
            if f == "role":
                cmd.add_argument(f, choices=["dev", "test"])
            else:
                cmd.add_argument(f, type=str if key == "review" else directory)
        if key == "review":
            cmd.add_argument(
                "--confirm",
                action="store_true",
                help="confirm common model, scales and star order",
            )
    args = vars(parser.parse_args())
    op = args.pop("op")
    name = args.pop("name")
    directory(name)
    if op == "audit":
        with stage(name, "audit") as (p, m):
            write(p / "audit.json", audit())
    else:
        func = {
            "demo": review,
            "review": review,
            "overlap": overlap,
            "pairs": pairs,
            "fit": fit,
            "predict": predict,
            "development": development,
            "freeze": freeze,
            "score": score,
            "verify": score,
        }[op]
        func(name, *args.values())


if __name__ == "__main__":
    try:
        run()
    except (
        ValueError,
        csv.Error,
        FileExistsError,
        FileNotFoundError,
        PermissionError,
    ) as exc:
        print("Input or destination:", exc, file=sys.stderr)
        sys.exit(2)
    except (IntegrityError, BadZipFile, subprocess.CalledProcessError) as exc:
        print("Integrity check:", exc, file=sys.stderr)
        sys.exit(3)
    except (MemoryError, ArithmeticError, ConvergenceWarning, OSError) as exc:
        print("Computation:", exc, file=sys.stderr)
        sys.exit(4)
