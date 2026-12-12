$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Py = Join-Path $Root ".venv\Scripts\python.exe"

Write-Host "[1/6] Fetching XAU/USD (GC=F proxy) 1H and 1D datasets..."
& $Py (Join-Path $Root "data\fetch_data.py")

Write-Host "[2/6] Running data-leakage & integrity audit (pytest)..."
& $Py -m pytest -v (Join-Path $Root "tests\test_leakage.py")

Write-Host "[3/6] Running Exp 1-4 training & evaluation suite..."
& $Py (Join-Path $Root "src\train_experiments.py")

Write-Host "[4/6] Generating 300 DPI figures..."
& $Py (Join-Path $Root "scripts\generate_figures.py")

Write-Host "[5/6] Building all 15 .docx modules..."
& $Py (Join-Path $Root "scripts\build_all_modules.py")

Write-Host "[6/6] Verifying all 15 .docx deliverables..."
& $Py (Join-Path $Root "scripts\verify_docx.py")

Write-Host "REPRODUCTION COMPLETE."
