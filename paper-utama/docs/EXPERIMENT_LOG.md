# Experiment Log

## Platform

| Field | Value |
|-------|--------|
| CPU | Intel Core i7-8550U @ 1.80GHz (8 logical CPUs) |
| RAM | 20 GB |
| GPU | AMD Radeon R7 M440 (not used for PQC bench) |
| OS | Windows 10 Pro 64-bit |
| SIMD | AVX2 (no AVX-512 on this platform) |

## Three-run protocol (journal)

| Run | Date | Notes |
|-----|------|--------|
| 1 | 2026-05-29 | `PQC_RUN_ID=1`, canonical `latency_single.csv` |
| 2 | 2026-05-29 | `PQC_RUN_ID=2`, files suffixed `_run2` |
| 3 | 2026-05-29 | `PQC_RUN_ID=3`, files suffixed `_run3` |

After runs: `python scripts/aggregate_runs.py`, `scripts/stats_ci.py`, `scripts/stats_analysis.py`.

**Latest aggregates:** Ed25519 median $51.6 \pm 3.5\,\mu$s; Dilithium3 $281.7 \pm 26.9\,\mu$s; relative TPS index $17.5 \pm 3.4\%$ (8 threads, batch 64).

## Reproducibility

```powershell
cd post-quantum-paper
.\scripts\run_all.ps1
```

## Parameters

- `SEED = 0x5047_4321_534F_4C41` (per-run: `SEED + run_id` via `PQC_RUN_ID`)
- `WARMUP_ITER = 1000`
- `MEASURE_ITER = 10000`
- Batch sizes: 1, 8, 32, 64, 128
- Threads: 1, 2, 4, 8

## Output files

- `latency_aggregate.csv`, `throughput_aggregate.csv`
- `latency_samples_all_runs.csv`, `statistical_tests.json`
- `fragmentation_sensitivity.csv`, `scheduler_ablation.csv`
- `vault_events.jsonl`
- Per-run: `*_run{N}.csv`

## Solana CU reference

- Default max compute units per transaction: 1,400,000 (`solana_compute_budget` in `reference.bib`).
- Documented native Ed25519 SigVerify tariff: ~1,500 CU/signature (protocol reference; used as $C_{\text{Ed25519}}$ anchor in Eq. cu-bridge).
- $\alpha=50{,}000$ from offline grid search maps measured $T_{cpu}$ into CU space; not a BPF instruction count.

## Platform rationale

- i7-8550U chosen as minimal AVX2 edge/light-client baseline, not validator proxy.
- Deliberately not AWS EC2: account-free reproducibility + bound feasibility on weakest plausible operator hardware; cloud replication deferred to future work.
