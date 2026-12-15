"""Stand-alone HTML reports. No remote assets."""

import csv
import json
from collections import defaultdict
from html import escape

import numpy as np

from .core import demo, estimates, require
from .inputs import digest
from .model import FIELDS, rows
from .record import stage, write

STYLE = """body{background:#f6f7f4;color:#142f36;font:17px/1.5 system-ui;max-width:900px;margin:6vh auto;padding:0 20px}
h1{font-size:clamp(2rem,6vw,4rem);line-height:1.04;letter-spacing:-.05em;margin:.4em 0}
h2{font-size:1.3rem;margin-top:2rem}small{color:#17665f;font-weight:700;letter-spacing:.1em}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
td,th{text-align:right;border-bottom:1px solid #c5d5cf;padding:10px}
th:first-child,td:first-child{text-align:left}section{overflow:auto}svg{width:100%;height:auto}"""
NAMES = {
    "CC": "Most likely star",
    "PCC": "Mean probability",
    "E": "Early grouping",
    "L": "Late grouping",
    "B": "Binary model",
}


def page(path, title, body):
    (path / "report.html").write_text(
        f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Low Star Share | {title}</title><style>{STYLE}</style><main><small>LOW STAR SHARE &nbsp; / &nbsp; LSS-01</small><h1>{title}</h1>{body}</main></html>',
        encoding="utf-8",
    )


def plot(d):
    # A symmetric axis keeps the sign of a product's advantage visible.
    bound = max(1, int(np.ceil(np.max(abs(d)))))
    counts, edges = np.histogram(d, bins=60, range=(-bound, bound))
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 295" role="img" aria-label="Histogram of early minus late absolute error, percentage points"><rect width="760" height="295" fill="#f6f7f4"/>'
    ]
    for i, n in enumerate(counts):
        h = 180 * n / max(counts)
        color = "#9d4929" if i < 30 else "#08766d"
        parts.append(
            f'<rect x="{50 + i * 11}" y="{225 - h}" width="10" height="{h}" fill="{color}"><title>{edges[i]:.2f} to {edges[i + 1]:.2f} points, {n} products</title></rect>'
        )
    parts.append(
        f'<path d="M50 225H710 M380 32V225" stroke="#69868a"/><g fill="#18383b" font-family="sans-serif" font-size="16"><text x="50" y="24">Early more accurate</text><text x="710" y="24" text-anchor="end">Late more accurate</text><text x="42" y="49" text-anchor="end">{max(counts)}</text><text x="50" y="247">−{bound}</text><text x="380" y="247" text-anchor="middle">0</text><text x="710" y="247" text-anchor="end">+{bound}</text><text x="380" y="282" text-anchor="middle">Difference in absolute error (percentage points)</text></g></svg>'
    )
    return "".join(parts)


def report(path, s, d):
    body = f"<p>{s['products']:,} products · 200 sampled reviews per product · errors in percentage points.</p>"
    if d is not None:
        main = s["contrasts"]["E-L"]
        body += f"<h2>Early error minus late error &nbsp; {main['mean']:+.4f}</h2>"
        if "20261214" in main:
            a, b = main["20261214"]
            body += f"<p>95% paired interval [{a:.4f}, {b:.4f}]. Decision at 0.5 points: <b>{s['decision']}</b>. Applies to this archive. Shared review representations may limit independence. The interval holds the trained model fixed.</p>"
        svg = plot(d)
        (path / "differences.svg").write_text(svg, encoding="utf-8")
        body += (
            svg
            + f"<p>Early closer for {main['negative']:,} products, late closer for {main['positive']:,}, ties {main['zero']:,}. Each bar counts products.</p>"
        )
    body += "<section><table><tr><th>Method</th><th>Mean error</th><th>Median</th><th>90th percentile</th><th>Bias</th><th>Unresolved</th></tr>"
    for k, item in s["methods"].items():
        body += (
            "<tr><td>"
            + NAMES.get(k, k)
            + "</td>"
            + "".join(
                f"<td>{item[field]:.4f}</td>" if field in item else "<td>—</td>"
                for field in ["mean", "median", "p90", "bias"]
            )
            + f"<td>{item['unresolved']}</td></tr>"
        )
    page(
        path,
        "Development check" if s["role"] == "dev" else "One- and two-star reviews",
        body
        + "</table></section><p>Lower error is better. Positive bias means overestimation. Variants change regularization or training proportions. See summary.json for all comparisons and errors.csv for individual results.</p>",
    )


def read_csv(file, header):
    with open(file, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        require(next(reader, None) == header, "invalid header: " + str(file))
        for i, row in enumerate(reader, 2):
            require(len(row) == len(header), f"invalid field count on line {i}")
            yield row


def review(name, scores=None, source=None, confirm=False):
    example = scores is None
    with stage(name, "demo" if example else "review") as (p, m):
        if example:
            r, s = demo()
            groups = {"Example": r}
        else:
            require(confirm, "confirm same model and order with --confirm")
            m["inputs"] = {
                k: digest(f) for k, f in [("scores", scores), ("source", source)]
            }
            header = [f"p{i}" for i in range(1, 6)]
            means = list(read_csv(source, header))
            require(len(means) == 1, "one source row required")
            s = np.asarray(means[0], float)
            groups = defaultdict(list)
            keys = set()
            for a, b, *values in read_csv(scores, ["product_id", "review_id", *header]):
                require(
                    a.strip() and b.strip() and (a, b) not in keys,
                    "empty or duplicate ID",
                )
                keys.add((a, b))
                groups[a].append(values)
            require(groups, "empty input")
        body = "<p>Share of one- and two-star ratings. Actual ratings unknown. No accuracy ranking.</p>"
        with (
            (p / "predictions.csv").open("w", encoding="utf-8", newline="") as f,
            (p / "details.jsonl").open("w", encoding="utf-8") as log,
        ):
            w = csv.writer(f)
            w.writerow(FIELDS)
            for i, (key, x) in enumerate(groups.items()):
                try:
                    values, info = estimates(x, s, example)
                except ValueError as exc:
                    raise ValueError(f"product {key}: {exc}") from exc
                log.write(
                    json.dumps({"product_id": key, **info}, allow_nan=False) + "\n"
                )
                if i < 50:
                    body += (
                        f"<h2>{escape(key)} · {len(x)} reviews"
                        + (" · outside 200-review benchmark" if len(x) != 200 else "")
                        + "</h2><table>"
                    )
                for row in rows(key, len(x), "primary", values, info):
                    w.writerow(row)
                    shown = (
                        f"{100 * row[4]:.4f}%"
                        if row[4] is not None
                        else escape(row[-1])
                    )
                    if i < 50:
                        body += f"<tr><td>{NAMES[row[2]]}</td><td>{shown}</td></tr>"
                if i < 50:
                    body += "</table>"
                if example:
                    for k, v in {
                        "CC": 0.375,
                        "PCC": 0.3625,
                        "L": 0.4,
                        "E": 0.336897356747,
                    }.items():
                        require(
                            values[k] is not None
                            and abs(values[k] - v)
                            < (1e-12 if k in ["CC", "PCC"] else 1e-5),
                            "demo check failed",
                        )
                    print(values)
        write(p / "summary.json", dict(products=len(groups), scope="estimates only"))
        page(
            p,
            "Worked example" if example else "Product estimates",
            body
            + "<p>First 50 products shown. See predictions.csv for all estimates.</p>",
        )
