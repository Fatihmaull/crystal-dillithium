# CRYSTALS-Dilithium Verification for Solana-Compatible Migration

Reproducible research artifact: **Sealevel-inspired** micro-benchmarks, network fragmentation bounds, analytical CU admission modeling, and a vault prototype for **CRYSTALS-Dilithium3** vs Ed25519.

**Repository:** [github.com/Fatihmaull/crystal-dillithium](https://github.com/Fatihmaull/crystal-dillithium)

## Quick start

```powershell
cd post-quantum-paper
.\scripts\run_all.ps1
```

Outputs:

- `experiments/results/*.csv` — measured benchmarks (source of truth for paper numbers)
- `paper/figures/*.pdf` — plots for LaTeX

## Build paper

```powershell
.\scripts\build_paper.ps1
```

Builds `main.pdf` (IEEE conference manuscript), optional `main_conference_short.pdf`, and `paper/journal/main_journal.pdf`. Close `main.pdf` in the viewer if the build reports ``can't write on file``. Requires MiKTeX/TeX Live (`pdflatex`, `bibtex`).

| Output | Source |
|--------|--------|
| `main.pdf` | [`main.tex`](main.tex) — expanded IEEE draft (~13 pages) |
| `main_conference_short.tex` | Archived ~5-page IEEE conference draft |
| `paper/journal/main_journal.pdf` | Journal submission (modular sections) |

## Scope

This work is a **feasibility study and benchmark artifact**. It does **not** modify Solana, Sealevel, SigVerify, TPU, or PoH, and does **not** claim mainnet TPS. Server AVX-512/GPU figures are literature-only projections.

## Repository layout

| Path | Purpose |
|------|---------|
| `main.tex` | Primary IEEE manuscript |
| `experiments/bench/` | Rust: Ed25519 vs Dilithium3 benchmarks + vault |
| `experiments/network/` | Fragmentation simulator (independent + correlated loss) |
| `experiments/scheduler/` | Analytical CU admission model simulation |
| `scripts/` | `run_all.ps1`, `build_paper.ps1`, plots, LaTeX tables |
| `paper/journal/` | Journal track (sections, tables, supplementary) |
| `paper/figures/` | Generated PDF figures |
| `docs/` | Submission checklist, experiment log, author response |

## Journal package

| Path | Purpose |
|------|---------|
| `paper/journal/main_journal.tex` | Q1-ready journal manuscript |
| `paper/journal/sections/` | Per-section LaTeX |
| `paper/journal/tables/` | Auto-generated from CSV |
| `docs/SUBMISSION.md` | Submit checklist |
| `docs/author_response_letter.txt` | Reviewer response mapping |

## Citation of numbers

All quantitative claims in the results section map to files under `experiments/results/`. Do not edit CSVs by hand; re-run `.\scripts\run_all.ps1` instead.

## License

Research artifact for academic use. See paper for algorithm attributions (NIST PQC, liboqs/pqcrypto-dilithium, ed25519-dalek).
