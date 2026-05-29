#!/usr/bin/env python3
"""Generate paper figures from experiments/results/*.csv"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "results"
FIGURES = ROOT / "paper" / "figures"


def load_csv(name: str) -> list[dict]:
    path = RESULTS / name
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def plot_tps_vs_concurrency() -> None:
    rows = load_csv("tps_relative.csv")
    by_batch: dict[int, list] = {}
    for r in rows:
        if int(r["threads"]) != 8:
            continue
        b = int(r["batch_size"])
        by_batch.setdefault(b, []).append(r)

    fig, ax = plt.subplots(figsize=(6, 4))
    for batch, items in sorted(by_batch.items()):
        xs = [int(i["batch_size"]) for i in items]
        ys = [float(i["relative_tps_index_pct"]) for i in items]
        ax.plot(xs, ys, marker="o", label=f"batch={batch}")
    ax.set_xlabel("Batch size")
    ax.set_ylabel("Relative TPS index (Dilithium3 / Ed25519, %)")
    ax.set_title("Throughput ratio at 8 threads (Sealevel-inspired)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "tps_vs_batch.pdf")
    fig.savefig(FIGURES / "tps_vs_batch.png", dpi=150)
    plt.close(fig)

    # threads vs relative at batch 64
    rows64 = [r for r in rows if int(r["batch_size"]) == 64]
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    ax2.plot(
        [int(r["threads"]) for r in rows64],
        [float(r["relative_tps_index_pct"]) for r in rows64],
        "s-",
        color="C1",
        label="Dilithium3",
    )
    ax2.axhline(100, color="C0", linestyle="--", label="Ed25519 baseline")
    ax2.set_xlabel("Worker threads")
    ax2.set_ylabel("Relative TPS index (%)")
    ax2.set_title("Parallel verification (batch=64)")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    fig2.tight_layout()
    fig2.savefig(FIGURES / "tps_vs_concurrency.pdf")
    fig2.savefig(FIGURES / "tps_vs_concurrency.png", dpi=150)
    plt.close(fig2)


def plot_latency_hist() -> None:
    samples = load_csv("latency_samples.csv")
    ed = [float(r["sample_us"]) for r in samples if r["scheme"] == "Ed25519"]
    dil = [float(r["sample_us"]) for r in samples if r["scheme"] == "Dilithium3"]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(ed, bins=50, alpha=0.6, label="Ed25519", density=True)
    ax.hist(dil, bins=50, alpha=0.6, label="Dilithium3", density=True)
    ax.set_xlabel("Verification latency (μs)")
    ax.set_ylabel("Density")
    ax.set_title("Single-signature verification latency")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "latency_hist.pdf")
    fig.savefig(FIGURES / "latency_hist.png", dpi=150)
    plt.close(fig)


def plot_fragment() -> None:
    rows = load_csv("fragmentation_results.csv")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(
        [float(r["packet_loss_rate"]) * 100 for r in rows],
        [float(r["reconstruction_success_pct"]) for r in rows],
        "o-",
        label="Independent (upper bound)",
    )
    corr_path = RESULTS / "fragmentation_correlated.csv"
    if corr_path.exists():
        corr = load_csv("fragmentation_correlated.csv")
        cc = [r for r in corr if r["model"] == "common_cause"]
        if cc:
            ax.plot(
                [float(r["packet_loss_rate"]) * 100 for r in cc],
                [float(r["reconstruction_success_pct"]) for r in cc],
                "s--",
                color="C1",
                label="Common-cause (lower bound)",
            )
        burst = [r for r in corr if r["model"] == "burst"]
        if burst:
            ax.plot(
                [float(r["packet_loss_rate"]) * 100 for r in burst],
                [float(r["reconstruction_success_pct"]) for r in burst],
                "^:",
                color="C2",
                label="Burst link",
            )
    ax.set_xlabel("Packet loss rate (%)")
    ax.set_ylabel("Reconstruction success (%)")
    ax.set_title("Fragment reassembly (TPU buffer model)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "fragment_success.pdf")
    fig.savefig(FIGURES / "fragment_success.png", dpi=150)
    plt.close(fig)


def plot_fragment_loss_bounds() -> None:
    corr_path = RESULTS / "fragmentation_correlated.csv"
    if not corr_path.exists():
        return
    corr = load_csv("fragmentation_correlated.csv")
    fig, ax = plt.subplots(figsize=(6, 4))
    styles = {
        "independent": ("o-", "Independent (optimistic upper bound)"),
        "common_cause": ("s--", "Common-cause (conservative lower bound)"),
        "burst": ("^:", "Burst link (correlated)"),
    }
    for model, (fmt, label) in styles.items():
        subset = [r for r in corr if r["model"] == model]
        if not subset:
            continue
        ax.plot(
            [float(r["packet_loss_rate"]) * 100 for r in subset],
            [float(r["reconstruction_success_pct"]) for r in subset],
            fmt,
            label=label,
        )
    ax.set_xlabel("Packet loss rate (%)")
    ax.set_ylabel("Reconstruction success (%)")
    ax.set_title("Fragmentation success bounds")
    ax.legend(fontsize=7)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "fragment_loss_bounds.pdf")
    fig.savefig(FIGURES / "fragment_loss_bounds.png", dpi=150)
    plt.close(fig)


def plot_throughput_heatmap() -> None:
    rows = load_csv("throughput_batch.csv")
    threads = sorted({int(r["threads"]) for r in rows})
    batches = sorted({int(r["batch_size"]) for r in rows})
    import numpy as np

    ed_map: dict[tuple[int, int], float] = {}
    dil_map: dict[tuple[int, int], float] = {}
    for r in rows:
        key = (int(r["threads"]), int(r["batch_size"]))
        vps = float(r["verifications_per_sec"])
        if r["scheme"] == "Ed25519":
            ed_map[key] = vps
        else:
            dil_map[key] = vps

    grid = np.zeros((len(threads), len(batches)))
    for i, t in enumerate(threads):
        for j, b in enumerate(batches):
            ed = ed_map.get((t, b), 0.0)
            dil = dil_map.get((t, b), 0.0)
            grid[i, j] = 100.0 * dil / ed if ed > 0 else 0.0

    fig, ax = plt.subplots(figsize=(7, 5))
    im = ax.imshow(grid, aspect="auto", cmap="YlOrRd", vmin=0, vmax=100)
    ax.set_xticks(range(len(batches)))
    ax.set_xticklabels(batches)
    ax.set_yticks(range(len(threads)))
    ax.set_yticklabels(threads)
    ax.set_xlabel("Batch size")
    ax.set_ylabel("Threads")
    ax.set_title("Relative TPS index (%) — Dilithium3 / Ed25519")
    plt.colorbar(im, ax=ax, label="Index (%)")
    fig.tight_layout()
    fig.savefig(FIGURES / "throughput_heatmap.pdf")
    fig.savefig(FIGURES / "throughput_heatmap.png", dpi=150)
    plt.close(fig)


def plot_fragment_sensitivity() -> None:
    path = RESULTS / "fragmentation_sensitivity.csv"
    if not path.exists():
        return
    rows = load_csv("fragmentation_sensitivity.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, mtu in zip(axes, [1280, 1400]):
        subset = [r for r in rows if int(r["mtu_bytes"]) == mtu and int(r["max_retries"]) == 0]
        for header in [32, 48, 64]:
            pts = [r for r in subset if int(r["header_bytes"]) == header]
            ax.plot(
                [float(r["packet_loss_rate"]) * 100 for r in pts],
                [float(r["reconstruction_success_pct"]) for r in pts],
                marker="o",
                label=f"hdr={header}B",
            )
        ax.set_title(f"MTU={mtu} B")
        ax.set_xlabel("Packet loss (%)")
        ax.set_ylabel("Reconstruction success (%)")
        ax.legend(fontsize=7)
        ax.grid(True, alpha=0.3)
    fig.suptitle("Fragmentation sensitivity")
    fig.tight_layout()
    fig.savefig(FIGURES / "fragment_sensitivity.pdf")
    fig.savefig(FIGURES / "fragment_sensitivity.png", dpi=150)
    plt.close(fig)


def plot_scheduler() -> None:
    rows = load_csv("scheduler_results.csv")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(
        [int(r["concurrency"]) for r in rows],
        [float(r["cu_utilization_pct"]) for r in rows],
        "o-",
    )
    ax.axhline(100, color="r", linestyle="--", alpha=0.5, label="CU cap")
    ax.set_xlabel("Concurrent PQC verifications")
    ax.set_ylabel("Aggregate CU utilization (%)")
    ax.set_title("W_total scheduling simulation")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "scheduler_cu.pdf")
    fig.savefig(FIGURES / "scheduler_cu.png", dpi=150)
    plt.close(fig)


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    plot_tps_vs_concurrency()
    plot_throughput_heatmap()
    plot_latency_hist()
    plot_fragment()
    plot_fragment_loss_bounds()
    plot_fragment_sensitivity()
    plot_scheduler()
    print(f"Figures written to {FIGURES}")


if __name__ == "__main__":
    main()
