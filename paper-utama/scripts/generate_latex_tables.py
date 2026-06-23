#!/usr/bin/env python3
"""Generate LaTeX table fragments from experiments/results CSV files."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "results"
OUT = ROOT / "paper" / "journal" / "tables"


def esc(s: str) -> str:
    return (
        s.replace("\\", "\\textbackslash{}")
        .replace("_", "\\_")
        .replace("%", "\\%")
        .replace("&", "\\&")
    )


def write_throughput_full() -> None:
    rows = list(csv.DictReader((RESULTS / "throughput_batch.csv").open(encoding="utf-8")))
    lines = [
        "% Auto-generated from throughput_batch.csv",
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Full throughput matrix (Ed25519 and Dilithium3).}",
        "\\label{tab:throughput-full}",
        "\\scriptsize",
        "\\begin{tabular}{lrrrr}",
        "\\toprule",
        "Scheme & Threads & Batch & vps & Rel.\\ index (\\%) \\\\",
        "\\midrule",
    ]
    for r in rows:
        lines.append(
            f"{r['scheme']} & {r['threads']} & {r['batch_size']} & "
            f"{float(r['verifications_per_sec']):.0f} & {float(r['tps_index_pct']):.1f} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "throughput_full.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_throughput_summary() -> None:
    rows = list(csv.DictReader((RESULTS / "throughput_batch.csv").open(encoding="utf-8")))
    # Representative rows: 8 threads batch 64, plus 1,1 and 4,32
    keys = {(8, 64), (1, 1), (4, 32), (8, 128)}
    sel = [r for r in rows if (int(r["threads"]), int(r["batch_size"])) in keys]
    lines = [
        "% Auto-generated summary throughput",
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Representative batch throughput configurations (single run canonical CSV).}",
        "\\label{tab:throughput-summary}",
        "\\begin{tabular}{lrrrr}",
        "\\toprule",
        "Scheme & Threads & Batch & vps & Rel.\\ index (\\%) \\\\",
        "\\midrule",
    ]
    for r in sel:
        lines.append(
            f"{r['scheme']} & {r['threads']} & {r['batch_size']} & "
            f"{float(r['verifications_per_sec']):.0f} & {float(r['tps_index_pct']):.1f} \\\\"
        )
    agg = list(csv.DictReader((RESULTS / "throughput_aggregate.csv").open(encoding="utf-8")))
    if agg:
        a = agg[0]
        lines.append("\\midrule")
        lines.append(
            f"\\multicolumn{{5}}{{l}}{{\\textit{{3-run mean @ 8$\\times$64:}} "
            f"Ed25519 {float(a['ed25519_vps_mean']):.0f} vps; "
            f"Dilithium3 {float(a['dilithium3_vps_mean']):.0f} vps; "
            f"index {float(a['relative_tps_index_pct_mean']):.1f}$\\pm${float(a['relative_tps_index_pct_std']):.1f}\\%}} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "throughput_summary.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_fragmentation() -> None:
    rows = list(csv.DictReader((RESULTS / "fragmentation_results.csv").open(encoding="utf-8")))
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Fragment reassembly success vs.\\ packet loss (10,000 trials per rate).}",
        "\\label{tab:fragmentation}",
        "\\begin{tabular}{lrrr}",
        "\\toprule",
        "Loss rate & Success (\\%) & Avg fragments & Gossip penalty (\\%) \\\\",
        "\\midrule",
    ]
    for r in rows:
        loss = float(r["packet_loss_rate"]) * 100
        lines.append(
            f"{loss:.0f}\\% & {r['reconstruction_success_pct']} & "
            f"{r['avg_fragments_per_tx']} & {r['gossip_latency_increase_pct']} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "fragmentation.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_fragmentation_bounds() -> None:
    path = RESULTS / "fragmentation_correlated.csv"
    if not path.exists():
        return
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    by_loss: dict[float, dict[str, str]] = {}
    for r in rows:
        loss = float(r["packet_loss_rate"])
        by_loss.setdefault(loss, {})[r["model"]] = r["reconstruction_success_pct"]
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Fragmentation success bounds: independent vs.\\ correlated loss (10{,}000 trials).}",
        "\\label{tab:fragmentation-bounds}",
        "\\scriptsize",
        "\\begin{tabular}{lrrr}",
        "\\toprule",
        "Loss & Independent & Common-cause & Burst \\\\",
        "\\midrule",
    ]
    for loss in sorted(by_loss.keys()):
        d = by_loss[loss]
        lines.append(
            f"{loss * 100:.0f}\\% & {d.get('independent', '--')} & "
            f"{d.get('common_cause', '--')} & {d.get('burst', '--')} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "fragmentation_bounds.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_scheduler_ablation() -> None:
    rows = list(csv.DictReader((RESULTS / "scheduler_ablation.csv").open(encoding="utf-8")))
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{$W_{total}$ scheduler ablation (1.4M CU cap).}",
        "\\label{tab:scheduler-ablation}",
        "\\begin{tabular}{lrrrrr}",
        "\\toprule",
        "Config & $\\alpha$ & $\\beta$ & $\\gamma$ & $T_{gpu}$ & Max conc. \\\\",
        "\\midrule",
    ]
    for r in rows:
        lines.append(
            f"{esc(r['config'])} & {int(float(r['alpha']))} & {int(float(r['beta']))} & "
            f"{int(float(r['gamma']))} & {r['t_gpu']} & {r['max_concurrency_no_stall']} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "scheduler_ablation.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_vault_ops() -> None:
    path = RESULTS / "vault_events.jsonl"
    if not path.exists():
        return
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Vault prototype operations (audit log).}",
        "\\label{tab:vault-ops}",
        "\\begin{tabular}{llrr}",
        "\\toprule",
        "Action & Success & Amount & Latency ($\\mu$s) \\\\",
        "\\midrule",
    ]
    for line in path.read_text(encoding="utf-8").strip().splitlines():
        ev = json.loads(line)
        lines.append(
            f"{esc(ev['action'])} & {'Yes' if ev['success'] else 'No'} & "
            f"{ev['amount']} & {ev['latency_us']} \\\\"
        )
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "vault_ops.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_sensitivity_supp() -> None:
    path = RESULTS / "fragmentation_sensitivity.csv"
    if not path.exists():
        return
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Fragmentation sensitivity (subset).}",
        "\\label{tab:frag-sensitivity}",
        "\\scriptsize",
        "\\begin{tabular}{rrrrr}",
        "\\toprule",
        "MTU & Header & Loss & Retries & Success (\\%) \\\\",
        "\\midrule",
    ]
    for r in rows[:24]:
        lines.append(
            f"{r['mtu_bytes']} & {r['header_bytes']} & "
            f"{float(r['packet_loss_rate'])*100:.0f}\\% & {r['max_retries']} & "
            f"{r['reconstruction_success_pct']} \\\\"
        )
    lines.append("\\multicolumn{5}{l}{\\textit{Full grid in CSV fragmentation\\_sensitivity.csv.}} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (OUT / "fragmentation_sensitivity.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_throughput_appendix_8t() -> None:
    rows = list(csv.DictReader((RESULTS / "throughput_batch.csv").open(encoding="utf-8")))
    batches = [1, 8, 32, 64, 128]
    ed = {int(r["batch_size"]): float(r["verifications_per_sec"]) for r in rows if r["scheme"] == "Ed25519" and int(r["threads"]) == 8}
    dil = {int(r["batch_size"]): float(r["verifications_per_sec"]) for r in rows if r["scheme"] == "Dilithium3" and int(r["threads"]) == 8}
    rel = {b: 100.0 * dil.get(b, 0) / ed[b] if ed.get(b) else 0 for b in batches}
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Throughput at 8 worker threads (canonical CSV).}",
        "\\label{tab:throughput-appendix}",
        "\\begin{tabular}{lrrrrr}",
        "\\toprule",
        " & $b{=}1$ & $b{=}8$ & $b{=}32$ & $b{=}64$ & $b{=}128$ \\\\",
        "\\midrule",
        "Ed25519 (vps) & "
        + " & ".join(f"{ed.get(b, 0):.0f}" for b in batches)
        + " \\\\",
        "Dilithium3 (vps) & "
        + " & ".join(f"{dil.get(b, 0):.0f}" for b in batches)
        + " \\\\",
        "Rel.\\ index (\\%) & "
        + " & ".join(f"{rel.get(b, 0):.1f}" for b in batches)
        + " \\\\",
        "\\bottomrule",
        "\\end{tabular}",
        "\\end{table}",
    ]
    (OUT / "throughput_appendix_8t.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    write_throughput_full()
    write_throughput_summary()
    write_throughput_appendix_8t()
    write_fragmentation()
    write_fragmentation_bounds()
    write_scheduler_ablation()
    write_vault_ops()
    write_sensitivity_supp()
    print(f"Wrote LaTeX tables to {OUT}")


if __name__ == "__main__":
    main()
