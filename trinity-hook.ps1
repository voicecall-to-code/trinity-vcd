# Trinity VCD - room-start hook (Windows name kept). Same as: python trinity.py hook
# Never blocks: max -TimeoutSec; on error shows why + the last confirmed result and retries for 3 minutes.
# usage: powershell -NoProfile -File trinity-hook.ps1 [-Config trinity.json] [-TimeoutSec 12] [-Lines 8]
param([string]$Config = "", [int]$TimeoutSec = 12, [int]$Lines = 8)
try {
    . (Join-Path $PSScriptRoot "trinity-common.ps1")
    $a = @("hook", "--timeout", "$TimeoutSec", "--lines", "$Lines")
    if ($Config) { $a += @("--config", $Config) }
    Invoke-Trinity $a
} catch { "[Trinity] $($_.Exception.Message)" }
exit 0
