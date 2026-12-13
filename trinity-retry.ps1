# Trinity VCD - background re-check (Windows name kept). Same as: python trinity.py retry
# usage: powershell -NoProfile -File trinity-retry.ps1 [-Config trinity.json] [-Tries 6] [-EverySec 30]
param([string]$Config = "", [int]$Tries = 6, [int]$EverySec = 30)
. (Join-Path $PSScriptRoot "trinity-common.ps1")
$a = @("retry", "--tries", "$Tries", "--every", "$EverySec")
if ($Config) { $a += @("--config", $Config) }
Invoke-Trinity $a
exit $script:TrinityExit
