#!/usr/bin/env python3
"""
Fragmented transaction propagation simulator (TPU reassembly).
MTU 1280 bytes, Dilithium3-sized payloads from bench summary.
"""

from __future__ import annotations

import csv
import json
import random
import uuid
from dataclasses import dataclass
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"
HEADER_BYTES = 48  # UUID + seq + total + flags
MTU = 1280
DEFAULT_SIG_BYTES = 3293
TRIALS = 10_000
LOSS_RATES = [0.0, 0.01, 0.05, 0.10]


@dataclass
class Fragment:
    tx_id: str
    seq: int
    total: int
    payload: bytes


def load_sig_size() -> int:
    summary = RESULTS / "summary.json"
    if summary.exists():
        data = json.loads(summary.read_text(encoding="utf-8"))
        return int(data.get("dilithium3_signature_bytes", DEFAULT_SIG_BYTES))
    return DEFAULT_SIG_BYTES


def fragment_transaction(tx_id: str, body: bytes, mtu: int = MTU) -> list[Fragment]:
    max_chunk = mtu - HEADER_BYTES
    chunks = [body[i : i + max_chunk] for i in range(0, len(body), max_chunk)]
    total = len(chunks)
    return [
        Fragment(tx_id=tx_id, seq=i, total=total, payload=chunk)
        for i, chunk in enumerate(chunks)
    ]


def simulate_independent_trial(
    body: bytes,
    loss_rate: float,
    rng: random.Random,
    mtu: int = MTU,
    header: int = HEADER_BYTES,
) -> tuple[bool, int, int]:
    """Independent Bernoulli loss per fragment (optimistic upper bound when paths differ)."""
    max_chunk = mtu - header
    chunks = [body[i : i + max_chunk] for i in range(0, len(body), max_chunk)]
    total = len(chunks)
    for _ in range(total):
        if rng.random() < loss_rate:
            return False, total, 1
    return True, total, 0


def simulate_common_cause_trial(
    body: bytes,
    loss_rate: float,
    rng: random.Random,
    mtu: int = MTU,
    header: int = HEADER_BYTES,
) -> tuple[bool, int, int]:
    """Common-cause path failure then independent per-fragment loss (conservative lower bound)."""
    max_chunk = mtu - header
    chunks = [body[i : i + max_chunk] for i in range(0, len(body), max_chunk)]
    total = len(chunks)
    if rng.random() < loss_rate:
        return False, total, total
    for _ in range(total):
        if rng.random() < loss_rate:
            return False, total, 1
    return True, total, 0


def simulate_burst_trial(
    body: bytes,
    loss_rate: float,
    rng: random.Random,
    mtu: int = MTU,
    header: int = HEADER_BYTES,
) -> tuple[bool, int, int]:
    """Two-state burst link: bad state elevates loss on all fragments in the trial."""
    max_chunk = mtu - header
    chunks = [body[i : i + max_chunk] for i in range(0, len(body), max_chunk)]
    total = len(chunks)
    in_bad = rng.random() < loss_rate
    effective_p = min(1.0, loss_rate * 5.0) if in_bad else loss_rate
    for _ in range(total):
        if rng.random() < effective_p:
            return False, total, 1
    return True, total, 0


def simulate_trial(
    body: bytes,
    loss_rate: float,
    rng: random.Random,
    mtu: int = MTU,
    header: int = HEADER_BYTES,
    max_retries: int = 0,
) -> tuple[bool, int, int]:
    tx_id = str(uuid.uuid4())
    max_chunk = mtu - header
    chunks = [body[i : i + max_chunk] for i in range(0, len(body), max_chunk)]
    total = len(chunks)
    frags = [
        Fragment(tx_id=tx_id, seq=i, total=total, payload=chunk)
        for i, chunk in enumerate(chunks)
    ]
    received: dict[int, Fragment] = {}
    pending = list(range(len(frags)))
    attempts = 0
    while pending and attempts <= max_retries:
        attempts += 1
        next_pending = []
        for idx in pending:
            if rng.random() < loss_rate:
                next_pending.append(idx)
                continue
            received[frags[idx].seq] = frags[idx]
        pending = next_pending
    success = len(received) == len(frags) and len(frags) > 0
    return success, len(frags), len(frags) - len(received)


def run() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    sig_size = load_sig_size()
    body = bytes(sig_size)  # abstract signed payload

    rows = []
    for loss in LOSS_RATES:
        rng = random.Random(42 + int(loss * 1000))
        ok = 0
        frag_counts: list[int] = []
        for _ in range(TRIALS):
            success, n_frag, _ = simulate_trial(body, loss, rng, mtu=MTU, header=HEADER_BYTES)
            ok += int(success)
            frag_counts.append(n_frag)
        rate = 100.0 * ok / TRIALS
        avg_frags = sum(frag_counts) / len(frag_counts)
        gossip_penalty_pct = max(0.0, (avg_frags - 1.0) * 8.0)  # simple delay model
        rows.append(
            {
                "packet_loss_rate": loss,
                "trials": TRIALS,
                "reconstruction_success_pct": round(rate, 2),
                "avg_fragments_per_tx": round(avg_frags, 2),
                "signature_bytes": sig_size,
                "mtu_bytes": MTU,
                "header_bytes": HEADER_BYTES,
                "gossip_latency_increase_pct": round(gossip_penalty_pct, 2),
            }
        )

    out = RESULTS / "fragmentation_results.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {out}")
    for r in rows:
        print(r)

    run_correlated_models(sig_size)
    run_sensitivity(sig_size)


def run_correlated_models(sig_size: int) -> None:
    """Compare independent vs correlated loss models for planning bounds."""
    body = bytes(sig_size)
    models = {
        "independent": simulate_independent_trial,
        "common_cause": simulate_common_cause_trial,
        "burst": simulate_burst_trial,
    }
    corr_rows = []
    for model_name, sim_fn in models.items():
        for loss in LOSS_RATES:
            rng = random.Random(9000 + int(loss * 1000) + hash(model_name) % 1000)
            ok = sum(sim_fn(body, loss, rng)[0] for _ in range(TRIALS))
            corr_rows.append(
                {
                    "packet_loss_rate": loss,
                    "model": model_name,
                    "trials": TRIALS,
                    "reconstruction_success_pct": round(100.0 * ok / TRIALS, 2),
                    "signature_bytes": sig_size,
                    "mtu_bytes": MTU,
                    "header_bytes": HEADER_BYTES,
                }
            )
    corr_out = RESULTS / "fragmentation_correlated.csv"
    with corr_out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(corr_rows[0].keys()))
        w.writeheader()
        w.writerows(corr_rows)
    print(f"Wrote {corr_out}")


def run_sensitivity(sig_size: int) -> None:
    body = bytes(sig_size)
    sens_rows = []
    for mtu in [1280, 1400]:
        for header in [32, 48, 64]:
            for loss in [0.0, 0.01, 0.05]:
                for retries in [0, 1]:
                    rng = random.Random(mtu + header + int(loss * 1000) + retries)
                    ok = sum(
                        simulate_trial(body, loss, rng, mtu=mtu, header=header, max_retries=retries)[0]
                        for _ in range(2000)
                    )
                    sens_rows.append(
                        {
                            "mtu_bytes": mtu,
                            "header_bytes": header,
                            "packet_loss_rate": loss,
                            "max_retries": retries,
                            "reconstruction_success_pct": round(100.0 * ok / 2000, 2),
                            "signature_bytes": sig_size,
                        }
                    )
    sens_out = RESULTS / "fragmentation_sensitivity.csv"
    with sens_out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sens_rows[0].keys()))
        w.writeheader()
        w.writerows(sens_rows)
    print(f"Wrote {sens_out}")


if __name__ == "__main__":
    run()
