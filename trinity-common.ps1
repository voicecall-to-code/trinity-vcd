# Trinity VCD v1.1 - Windows helper. All the work is done by trinity.py (one file for Windows, Mac, Linux);
# the trinity-*.ps1 files only keep the old Windows command names working.
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
$script:TrinityExit = 0

# First working Python 3: python, python3, py -3 (skips the Microsoft Store placeholder, which prints nothing).
function Find-TrinityPython {
    foreach ($cand in @(@("python"), @("python3"), @("py", "-3"))) {
        if (-not (Get-Command $cand[0] -ErrorAction SilentlyContinue)) { continue }
        $rest = @($cand | Select-Object -Skip 1)
        $v = & $cand[0] @rest -c "import sys; print(1 if sys.version_info[:2] >= (3, 8) else 0)" 2>$null
        if ("$v".Trim() -eq "1") { return ,$cand }
    }
    return $null
}

function Invoke-Trinity([string[]]$TrinityArgs) {
    $py = Find-TrinityPython
    if (-not $py) {
        "[Trinity] Python 3 not found - install it free from https://www.python.org/downloads/ (tick 'Add python.exe to PATH')"
        $script:TrinityExit = 3; return
    }
    $rest = @($py | Select-Object -Skip 1)
    & $py[0] @rest (Join-Path $PSScriptRoot "trinity.py") @TrinityArgs
    $script:TrinityExit = $LASTEXITCODE
}
