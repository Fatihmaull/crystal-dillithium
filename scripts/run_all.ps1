# Reproduce all experiments and figures (Windows PowerShell)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "=== Building Rust benchmarks ==="
Set-Location "$Root\experiments\bench"
cargo build --release
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== Running pqc-bench (3 independent runs) ==="
foreach ($runId in 1..3) {
    Write-Host "  Run $runId ..."
    $env:PQC_RUN_ID = "$runId"
    cargo run --release --bin pqc-bench --quiet
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
Remove-Item Env:PQC_RUN_ID -ErrorAction SilentlyContinue

Write-Host "=== Aggregate runs + statistics ==="
python "$Root\scripts\aggregate_runs.py"
python "$Root\scripts\stats_ci.py"
python "$Root\scripts\stats_analysis.py"

Write-Host "=== Vault prototype ==="
cargo run --release --bin pqc-vault --quiet -- init
cargo run --release --bin pqc-vault --quiet -- deposit 1000
cargo run --release --bin pqc-vault --quiet -- withdraw 500
cargo run --release --bin pqc-vault --quiet -- verify-fail

Write-Host "=== Network fragmentation sim ==="
python "$Root\experiments\network\fragment_sim.py"

Write-Host "=== Scheduler sim ==="
python "$Root\experiments\scheduler\w_total_sim.py"

Write-Host "=== Plotting figures ==="
pip install matplotlib -q 2>$null
python "$Root\scripts\plot_results.py"

Write-Host "=== Done. Results: experiments\results | Figures: paper\figures ==="
