# Build conference and journal PDFs (MiKTeX / TeX Live)
# MiKTeX may write "check for updates" to stderr; use Continue during TeX calls.
$ErrorActionPreference = "Stop"
$PrevEAP = $ErrorActionPreference

$Root = Split-Path -Parent $PSScriptRoot



$miktexBin = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64"

if (Test-Path "$miktexBin\pdflatex.exe") {

    $env:Path = "$miktexBin;$env:Path"

}

$env:MIKTEX_AUTO_INSTALL = "1"

$env:MIKTEX_ENABLE_INSTALLER = "1"



function Build-Tex {

    param([string]$Dir, [string]$Main)

    Push-Location $Dir

    try {
        $ErrorActionPreference = "Continue"
        Write-Host "Building $Dir\$Main.tex ..."
        cmd /c "pdflatex -interaction=nonstopmode $Main >nul 2>&1"
        cmd /c "bibtex $Main >nul 2>&1"
        cmd /c "pdflatex -interaction=nonstopmode $Main >nul 2>&1"
        cmd /c "pdflatex -interaction=nonstopmode $Main >nul 2>&1"
        $ErrorActionPreference = $PrevEAP

        if (Test-Path "$Main.pdf") {

            $pages = (Get-Item "$Main.pdf").Length

            Write-Host "OK: $Dir\$Main.pdf ($pages bytes)"

        } else {

            Write-Warning "PDF not produced for $Dir\$Main.tex - see $Main.log"

        }

    } finally {

        Pop-Location

    }

}



if (-not (Get-Command pdflatex -ErrorAction SilentlyContinue)) {

    Write-Warning "pdflatex not in PATH. Install MiKTeX, then re-run."

    exit 1

}



# Root main.tex: if main.pdf is open in the IDE, MiKTeX cannot overwrite it.
function Build-MainExpanded {
    Push-Location $Root
    try {
        $ErrorActionPreference = "Continue"
        $before = if (Test-Path "main.pdf") { (Get-Item "main.pdf").Length } else { 0 }
        cmd /c "pdflatex -interaction=nonstopmode main >nul 2>&1"
        cmd /c "bibtex main >nul 2>&1"
        cmd /c "pdflatex -interaction=nonstopmode main >nul 2>&1"
        cmd /c "pdflatex -interaction=nonstopmode main >nul 2>&1"
        $locked = $false
        if (Test-Path "main.log") {
            $log = Get-Content "main.log" -Raw
            if ($log -match "can't write on file ``main.pdf") { $locked = $true }
        }
        if ($locked -or -not (Test-Path "main.pdf") -or ((Get-Item "main.pdf").Length -eq $before -and $before -lt 400000)) {
            Write-Host "main.pdf locked or stale; building main_expanded.pdf ..."
            cmd /c "pdflatex -interaction=nonstopmode -jobname=main_expanded main >nul 2>&1"
            cmd /c "bibtex main_expanded >nul 2>&1"
            cmd /c "pdflatex -interaction=nonstopmode -jobname=main_expanded main >nul 2>&1"
            cmd /c "pdflatex -interaction=nonstopmode -jobname=main_expanded main >nul 2>&1"
            if (Test-Path "main_expanded.pdf") {
                try {
                    Copy-Item "main_expanded.pdf" "main.pdf" -Force
                    Write-Host "OK: main.pdf updated from main_expanded.pdf"
                } catch {
                    Write-Warning "Close main.pdf in the editor, then run: Copy-Item main_expanded.pdf main.pdf -Force"
                    Write-Host "OK: main_expanded.pdf (use until main.pdf is closed)"
                }
            }
        } elseif (Test-Path "main.pdf") {
            Write-Host "OK: $Root\main.pdf ($((Get-Item main.pdf).Length) bytes)"
        }
    } finally {
        Pop-Location
    }
}

Build-MainExpanded

Build-Tex -Dir "$Root\paper\journal" -Main "main_journal"

Build-Tex -Dir "$Root\paper\journal" -Main "supplementary"
Build-Tex -Dir "$Root\paper\journal" -Main "main_journal_combined"

Write-Host "Done."


