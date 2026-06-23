# Q1 journal submission checklist

## Pre-submit quality
- [x] All numbers traceable to `experiments/results/*.csv` or `.json`
- [x] No EPYC/RTX claims as author measurements
- [x] Three-run aggregates + `statistical_tests.json`
- [x] Limitations in journal Discussion
- [x] Reviewer Q1 response: title reframe, correlated loss bounds, CU model scope, typography (see docs/author_response_letter.txt)
- [ ] Internal advisor review (Wisnu) — **author action**

## Artifacts
- [x] `scripts/run_all.ps1` end-to-end
- [ ] Git tag `v1.0-artifact` — **run:** `git tag v1.0-artifact && git push origin v1.0-artifact`
- [ ] Zenodo upload; replace `zenodo_placeholder` in `reference.bib` and `main_journal.tex`

## PDF build
```powershell
.\scripts\build_paper.ps1
```
Requires MiKTeX/TeX Live (`pdflatex`, `bibtex`). Journal target: ≥18 pages formatted after expansion.

## Journal shortlist (Scopus Q1 candidates)
| Journal | Fit | Risk |
|---------|-----|------|
| Future Generation Computer Systems | Distributed performance | Needs very strong evaluation |
| Computers & Security | PQC + blockchain security | Threat model scrutiny |
| Blockchain: Research and Applications | On-chain topic | Newer journal |

## Files to submit
- `paper/journal/main_journal.pdf`
- `paper/journal/supplementary.pdf`
- `docs/cover_letter_template.txt` (filled for target journal)
- Highlights (in manuscript)
- Graphical abstract (optional, 2 pages Elsevier)

## Similarity / ethics
- Conflict of interest: none (stated in manuscript)
- Funding: department acknowledgment only
- Generative AI: IEEE-style disclosure in Acknowledgment (`main.tex`); names systems, sections II--V + appendices + code, author accountability statement
