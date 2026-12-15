"""Likelihood adjustment and cross-checks from LSS-01."""

import numpy as np
from scipy.optimize import minimize


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def probabilities(x, k, zeros=False):
    x = np.asarray(x, float)
    require(
        x.ndim == 2 and len(x) > 0 and x.shape[1] == k,
        "expected nonempty probability rows",
    )
    require(
        np.isfinite(x).all() and (x >= 0 if zeros else x > 0).all() and (x <= 1).all(),
        "invalid probability",
    )
    total = x.sum(1, keepdims=True)
    deviation = float(np.max(abs(total - 1)))
    require(deviation <= 1e-10, "probability sum differs from one")
    return x / total, deviation


def group(x):
    return np.stack((x[..., :2].sum(-1), x[..., 2:].sum(-1)), axis=-1)


def objective(a, q):
    b = a @ q
    if b.min() <= 0:
        return np.inf, np.zeros_like(q)
    return -np.log(b).mean(), -(a.T @ (1 / b)) / len(b)


def binary(a):
    delta = a[:, 0] - a[:, 1]

    def derivative(u):
        with np.errstate(divide="ignore"):
            return (delta / (u * a[:, 0] + (1 - u) * a[:, 1])).mean()

    if derivative(0) <= 0:
        return 0.0
    if derivative(1) >= 0:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if derivative(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def refine(a, q):
    """Newton steps on the active face, with feasible backtracking."""
    for _ in range(12):
        loss, g = objective(a, q)
        if q @ g - g.min() < 1e-10:
            break
        pivot = int(q.argmax())
        free = np.where((q > 1e-12) | (g < q @ g - 1e-9))[0]
        free = free[free != pivot]
        if not len(free):
            break
        z = (a[:, free] - a[:, [pivot]]) / (a @ q)[:, None]
        step = np.zeros_like(q)
        try:
            step[free] = np.linalg.solve(z.T @ z / len(a), g[pivot] - g[free])
        except np.linalg.LinAlgError:
            break
        step[pivot] = -step.sum()
        if not np.any(step < 0):
            break
        t = min(1.0, np.min(-q[step < 0] / step[step < 0]))
        for _ in range(20):
            trial = np.maximum(q + t * step, 0.0)
            trial /= trial.sum()
            if objective(a, trial)[0] <= loss + 1e-15:
                q = trial
                break
            t *= 0.5
        else:
            break
    return q


def adjust(r, s, lower=None):
    k = len(s)
    a = r / s
    log = []
    singular = np.linalg.svd(a[:, :-1] - a[:, [-1]], compute_uv=False)
    if (
        len(singular) < k - 1
        or singular[-1] <= 1e-10 * singular[0]
        or np.all(r == r[0])
        and np.allclose(r[0], s, atol=1e-15, rtol=0)
    ):
        return None, {"reason": "insufficient rank", "attempts": log}
    check = binary(a) if k == 2 else None
    for tol, steps in [(1e-12, 1000), (1e-14, 2000)]:
        attempt = {"ftol": tol, "solutions": []}
        log.append(attempt)
        try:
            for start in [s] if k == 2 else [s, np.full(k, 1 / k)]:
                sol = minimize(
                    lambda q: objective(a, q),
                    start,
                    jac=True,
                    method="SLSQP",
                    bounds=[(0.0, 1.0)] * k,
                    constraints=dict(
                        type="eq", fun=lambda q: q.sum() - 1, jac=lambda q: np.ones(k)
                    ),
                    options=dict(ftol=tol, maxiter=steps),
                )
                q = sol.x
                info = {"iterations": sol.nit, "message": str(sol.message)}
                attempt["solutions"].append(info)
                require(sol.success, "optimizer failure")
                require(
                    q.min() >= -1e-10
                    and q.max() <= 1 + 1e-10
                    and abs(q.sum() - 1) <= 1e-10,
                    "infeasible",
                )
                q = q.clip(0, 1)
                q /= q.sum()
                if steps == 2000:
                    info["before_refinement"] = q.tolist()
                    q = refine(a, q)
                loss, g = objective(a, q)
                require(np.isfinite(loss), "zero likelihood")
                gap = float(q @ g - g.min())
                share = float(q[0] if k == 2 else q[:2].sum())
                info.update(gap=gap, share=share, likelihood=float(-loss))
                require(-1e-12 <= gap <= 1e-7, "optimality gap")
                require(lower is None or -loss >= lower - 1e-7, "likelihood order")
                if len(attempt["solutions"]) == 1:
                    candidate = q
            reference = check if k == 2 else share
            attempt["reference"] = reference
            require(
                abs(attempt["solutions"][0]["share"] - reference) <= 1e-5,
                "cross-check disagreement",
            )
            return candidate, {"reason": "", "attempts": log}
        except ValueError as exc:
            attempt["failure"] = str(exc)
    return None, {"reason": log[-1]["failure"], "attempts": log}


def estimates(rows, source, fixture=False):
    k = len(source)
    r, dr = probabilities(rows, k, fixture)
    s, ds = probabilities([source], k)
    s = s[0]
    details = {"max_deviation": max(dr, ds)}
    if k == 2:
        b, details["B"] = adjust(r, s)
        return {"B": None if b is None else float(b[0])}, details
    require(k == 5, "expected five columns")
    gr, gs = group(r), group(s)
    mean = r.mean(0)
    require(abs(group(mean)[0] - gr[:, 0].mean()) <= 1e-12, "PCC mismatch")
    e, details["E"] = adjust(gr, gs)
    lower = None if e is None else -objective(gr / gs, e)[0]
    late, details["L"] = adjust(r, s, lower)
    details.update(PCC5=mean.tolist(), L5=None if late is None else late.tolist())
    return {
        "CC": float((r.argmax(1) < 2).mean()),
        "PCC": float(gr[:, 0].mean()),
        "E": None if e is None else float(e[0]),
        "L": None if late is None else float(late[:2].sum()),
    }, details


def demo():
    rows = np.eye(5)
    rows[0, [0, 2]] = [0.75, 0.25]
    rows[2, [0, 2]] = [0.25, 0.75]
    return np.repeat(rows, [11, 4, 9, 8, 8], axis=0), np.full(5, 0.2)
