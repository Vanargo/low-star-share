import numpy as np

from lowstar import analysis


def test_full_overlap_path(tmp_path, monkeypatch):
    n = 5000
    headers = "product_id,n,method,variant,low_share,status,reason\n"
    body = "".join(
        f"{i},200,{k},primary,0.5,ok,\n" for i in range(n) for k in ("E", "L")
    )
    (tmp_path / "predictions.csv").write_text(headers + body)
    detail = '{"id":%d,"empirical":{"scores":"x"},"primary":{"scores":"x","PCC5":null,"L5":[0.25,0.25,0.25,0.25,0],"E":{"attempts":[]},"L":{"attempts":[]}}}\n'
    (tmp_path / "details.jsonl").write_text("".join(detail % i for i in range(n)))
    monkeypatch.setattr(
        analysis,
        "predictions",
        lambda *a: {("primary", m): np.full(n, 0.5) for m in ("E", "L")},
    )
    monkeypatch.setattr(
        analysis,
        "intervals",
        lambda c, seed: {"E-L": [0.0, 0.0] if seed == 20261214 else [0.6, 0.7]},
    )
    matches = {
        "test": {
            ("training" if i < 17 else "dev") + f"-0/test-{i}": 1 for i in range(143)
        }
    }
    result, d = analysis.evaluate(
        tmp_path, tmp_path, "test", np.full((n, 5), 0.2), [0.2] * 5, matches
    )
    assert result["excluding_matches"]["training"]["n"] == 4983
    assert result["excluding_matches"]["either"]["n"] == 4857
    assert result["decision"] == "unstable" and not d.any()
