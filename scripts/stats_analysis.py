#!/usr/bin/env python3
"""Formal statistical tests for Ed25519 vs Dilithium3 latency."""
from __future__ import annotations

import csv
import json
import math
import random
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "experiments" / "results"


def load_samples() -> tuple[list[float], list[float]]:
    path = RESULTS / "latency_samples_all_runs.csv"
    if not path.exists():
        path = RESULTS / "latency_samples.csv"
    ed, dil = [], []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            v = float(row["sample_us"])
            if row["scheme"] == "Ed25519":
                ed.append(v)
            else:
                dil.append(v)
    return ed, dil


def mann_whitney_u(x: list[float], y: list[float]) -> tuple[float, float]:
    """Simple Mann-Whitney U with normal approximation for p-value."""
    n1, n2 = len(x), len(y)
    combined = [(v, 0) for v in x] + [(v, 1) for v in y]
    combined.sort(key=lambda t: t[0])
    ranks = [0.0] * len(combined)
    i = 0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        avg_rank = (i + j + 1) / 2.0
        for k in range(i, j):
            ranks[k] = avg_rank
        i = j
    r1 = sum(ranks[i] for i, (_, g) in enumerate(combined) if g == 0)
    u1 = r1 - n1 * (n1 + 1) / 2
    u2 = n1 * n2 - u1
    u = min(u1, u2)
    mu = n1 * n2 / 2
    sigma = math.sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
    if sigma == 0:
        return u, 0.0
    z = abs((u - mu) / sigma)
    # two-tailed normal approx
    p = 2 * (1 - 0.5 * (1 + math.erf(z / math.sqrt(2))))
    return u, p


def cohens_d(x: list[float], y: list[float]) -> float:
    n1, n2 = len(x), len(y)
    m1, m2 = sum(x) / n1, sum(y) / n2
    v1 = sum((a - m1) ** 2 for a in x) / (n1 - 1) if n1 > 1 else 0
    v2 = sum((b - m2) ** 2 for b in y) / (n2 - 1) if n2 > 1 else 0
    sp = math.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
    if sp == 0:
        return 0.0
    return (m2 - m1) / sp


def welch_ttest(x: list[float], y: list[float]) -> tuple[float, float]:
    n1, n2 = len(x), len(y)
    m1 = sum(x) / n1
    m2 = sum(y) / n2
    v1 = sum((a - m1) ** 2 for a in x) / (n1 - 1)
    v2 = sum((b - m2) ** 2 for b in y) / (n2 - 1)
    se = math.sqrt(v1 / n1 + v2 / n2)
    if se == 0:
        return 0.0, 0.0
    t = (m2 - m1) / se
    # approximate p via normal for large n
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(t) / math.sqrt(2))))
    return t, p


def main() -> None:
    ed, dil = load_samples()
    if len(ed) < 100 or len(dil) < 100:
        print("Not enough samples for analysis")
        return
  # subsample for speed if huge
    rng = random.Random(42)
    if len(ed) > 5000:
        ed = [ed[rng.randrange(len(ed))] for _ in range(5000)]
        dil = [dil[rng.randrange(len(dil))] for _ in range(5000)]

    u, p_mw = mann_whitney_u(ed, dil)
    t, p_welch = welch_ttest(ed, dil)
    d = cohens_d(ed, dil)

    out = {
        "mann_whitney_u": round(u, 2),
        "mann_whitney_p_approx": round(p_mw, 6),
        "welch_t": round(t, 4),
        "welch_p_approx": round(p_welch, 6),
        "cohens_d": round(d, 4),
        "ed25519_n": len(ed),
        "dilithium3_n": len(dil),
        "interpretation": "significant at alpha=0.05" if p_mw < 0.05 else "not significant",
    }
    path = RESULTS / "statistical_tests.json"
    path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote {path}")
    print(out)


if __name__ == "__main__":
    main()
