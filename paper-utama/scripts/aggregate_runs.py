#!/usr/bin/env python3
"""Aggregate multi-run benchmark CSVs into mean/std summary files."""
from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "experiments" / "results"
RUNS = [1, 2, 3]


def load_latency_runs() -> dict[str, list[dict]]:
    by_scheme: dict[str, list[dict]] = {}
    for rid in RUNS:
        path = RESULTS / f"latency_single_run{rid}.csv"
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                by_scheme.setdefault(row["scheme"], []).append(row)
    return by_scheme


def aggregate_latency() -> None:
    rows_out = []
    for scheme, runs in load_latency_runs().items():
        if not runs:
            continue
        means = [float(r["mean_us"]) for r in runs]
        medians = [float(r["median_us"]) for r in runs]
        p95s = [float(r["p95_us"]) for r in runs]
        rows_out.append(
            {
                "scheme": scheme,
                "mean_us_avg": round(statistics.mean(means), 3),
                "mean_us_std": round(statistics.stdev(means), 3) if len(means) > 1 else 0.0,
                "median_us_avg": round(statistics.mean(medians), 3),
                "median_us_std": round(statistics.stdev(medians), 3) if len(medians) > 1 else 0.0,
                "p95_us_avg": round(statistics.mean(p95s), 3),
                "p95_us_std": round(statistics.stdev(p95s), 3) if len(p95s) > 1 else 0.0,
                "n_runs": len(runs),
            }
        )
    out = RESULTS / "latency_aggregate.csv"
    if rows_out:
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
            w.writeheader()
            w.writerows(rows_out)
        print(f"Wrote {out}")


def aggregate_throughput() -> None:
    """Aggregate relative TPS at 8 threads, batch 64 across runs."""
    rel_vals: list[float] = []
    ed_vals: list[float] = []
    dil_vals: list[float] = []
    for rid in RUNS:
        path = RESULTS / f"tps_relative_run{rid}.csv"
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if int(row["threads"]) == 8 and int(row["batch_size"]) == 64:
                    rel_vals.append(float(row["relative_tps_index_pct"]))
                    ed_vals.append(float(row["ed25519_vps"]))
                    dil_vals.append(float(row["dilithium3_vps"]))
    if not rel_vals:
        return
    out = RESULTS / "throughput_aggregate.csv"
    row = {
        "threads": 8,
        "batch_size": 64,
        "relative_tps_index_pct_mean": round(statistics.mean(rel_vals), 2),
        "relative_tps_index_pct_std": round(statistics.stdev(rel_vals), 2) if len(rel_vals) > 1 else 0.0,
        "ed25519_vps_mean": round(statistics.mean(ed_vals), 2),
        "dilithium3_vps_mean": round(statistics.mean(dil_vals), 2),
        "n_runs": len(rel_vals),
    }
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        w.writeheader()
        w.writerow(row)
    print(f"Wrote {out}")


def merge_latency_samples() -> None:
    """Concatenate run sample files for stats_analysis."""
    out = RESULTS / "latency_samples_all_runs.csv"
    with out.open("w", newline="", encoding="utf-8") as fout:
        w = csv.writer(fout)
        w.writerow(["run_id", "scheme", "sample_us"])
        for rid in RUNS:
            path = RESULTS / f"latency_samples_run{rid}.csv"
            if not path.exists():
                continue
            with path.open(encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    w.writerow([rid, row["scheme"], row["sample_us"]])
    print(f"Wrote {out}")


def main() -> None:
    aggregate_latency()
    aggregate_throughput()
    merge_latency_samples()


if __name__ == "__main__":
    main()
