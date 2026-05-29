#!/usr/bin/env python3
"""
Dynamic W_total scheduling simulation calibrated from bench throughput.
Includes ablation and literature-based server GPU projection.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"
W_BASE = 5_000.0
MAX_CU_PER_TX = 1_400_000.0
CONCURRENCY_LEVELS = [1, 2, 4, 8, 16, 32, 64, 128]
# Literature-inspired GPU efficiency factor (projection only, not measured here)
T_GPU_SERVER_PROJECTION = 0.35


def load_t_cpu() -> float:
    for name in ("tps_relative.csv", "tps_relative_run1.csv"):
        path = RESULTS / name
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if int(row["threads"]) == 8 and int(row["batch_size"]) == 64:
                    ed = float(row["ed25519_vps"])
                    dil = float(row["dilithium3_vps"])
                    if dil > 0:
                        return min(1.0, dil / ed)
    return 0.08


def w_total(t_cpu: float, t_gpu: float, alpha: float, beta: float, gamma: float) -> float:
    return W_BASE + alpha * t_cpu + beta * t_gpu + gamma * (t_cpu * t_gpu)


def grid_search(t_cpu: float, t_gpu: float = 0.0) -> tuple[float, float, float]:
    best = (1.0, 0.0, 0.0)
    best_stall = 1.0
    for alpha in [50_000, 100_000, 200_000, 400_000, 800_000]:
        for beta in [0.0, 10_000.0, 50_000.0]:
            for gamma in [0.0, 5_000.0]:
                stalls = 0
                for c in CONCURRENCY_LEVELS:
                    if c * w_total(t_cpu, t_gpu, alpha, beta, gamma) > MAX_CU_PER_TX:
                        stalls += 1
                stall_rate = stalls / len(CONCURRENCY_LEVELS)
                if stall_rate < best_stall:
                    best_stall = stall_rate
                    best = (alpha, beta, gamma)
    return best


def run_ablation(t_cpu: float) -> None:
    configs = [
        ("alpha_only", 50_000, 0.0, 0.0, 0.0),
        ("beta_only", 0.0, 10_000, 0.0, 0.0),
        ("gamma_only", 0.0, 0.0, 5_000, 0.0),
        ("full_client", 50_000, 0.0, 0.0, 0.0),
        ("full_server_proj", 50_000, 10_000, 5_000, T_GPU_SERVER_PROJECTION),
    ]
    rows = []
    for name, alpha, beta, gamma, t_gpu in configs:
        stalls = sum(
            1
            for c in CONCURRENCY_LEVELS
            if c * w_total(t_cpu, t_gpu, alpha, beta, gamma) > MAX_CU_PER_TX
        )
        rows.append(
            {
                "config": name,
                "alpha": alpha,
                "beta": beta,
                "gamma": gamma,
                "t_gpu": t_gpu,
                "stall_count": stalls,
                "max_concurrency_no_stall": max(
                    (c for c in CONCURRENCY_LEVELS if c * w_total(t_cpu, t_gpu, alpha, beta, gamma) <= MAX_CU_PER_TX),
                    default=0,
                ),
            }
        )
    out = RESULTS / "scheduler_ablation.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {out}")


def run() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    t_cpu = load_t_cpu()
    alpha, beta, gamma = grid_search(t_cpu)

    rows = []
    for c in CONCURRENCY_LEVELS:
        w = w_total(t_cpu, 0.0, alpha, beta, gamma)
        cu_load = c * w
        util = 100.0 * min(cu_load, MAX_CU_PER_TX) / MAX_CU_PER_TX
        rows.append(
            {
                "concurrency": c,
                "w_total": round(w, 2),
                "aggregate_cu": round(cu_load, 2),
                "cu_utilization_pct": round(util, 2),
                "stalled": int(cu_load > MAX_CU_PER_TX),
                "t_cpu": round(t_cpu, 4),
                "alpha": alpha,
                "beta": beta,
                "gamma": gamma,
            }
        )

    out = RESULTS / "scheduler_results.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    meta = {
        "w_base": W_BASE,
        "max_cu_per_tx": MAX_CU_PER_TX,
        "t_cpu_calibrated": t_cpu,
        "alpha": alpha,
        "beta": beta,
        "gamma": gamma,
        "t_gpu_server_projection": T_GPU_SERVER_PROJECTION,
    }
    (RESULTS / "scheduler_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    run_ablation(t_cpu)
    print(f"Wrote {out}")
    print(meta)


if __name__ == "__main__":
    run()
