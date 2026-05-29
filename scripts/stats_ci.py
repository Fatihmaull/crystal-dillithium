#!/usr/bin/env python3
"""Bootstrap 95% CI for latency samples."""
import csv
import random
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "experiments" / "results"
N_BOOT = 2000


def bootstrap_ci(samples: list[float]) -> tuple[float, float, float]:
    rng = random.Random(99)
    n = len(samples)
    means = []
    for _ in range(N_BOOT):
        draw = [samples[rng.randrange(n)] for _ in range(n)]
        means.append(sum(draw) / n)
    means.sort()
    lo = means[int(0.025 * N_BOOT)]
    hi = means[int(0.975 * N_BOOT)]
    return sum(samples) / n, lo, hi


def main() -> None:
    rows = list(csv.DictReader((RESULTS / "latency_samples.csv").open()))
    out_rows = []
    for scheme in ("Ed25519", "Dilithium3"):
        vals = [float(r["sample_us"]) for r in rows if r["scheme"] == scheme]
        mean, lo, hi = bootstrap_ci(vals)
        out_rows.append(
            {
                "scheme": scheme,
                "mean_us": round(mean, 3),
                "ci95_low_us": round(lo, 3),
                "ci95_high_us": round(hi, 3),
            }
        )
    path = RESULTS / "latency_ci95.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)
    print(f"Wrote {path}")
    for r in out_rows:
        print(r)


if __name__ == "__main__":
    main()
