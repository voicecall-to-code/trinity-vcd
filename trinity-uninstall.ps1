# Trinity VCD - remove what Trinity left on this computer (your notes are kept). Same as: python trinity.py uninstall
# usage: powershell -NoProfile -File trinity-uninstall.ps1 [-Shared] [-Config trinity.json]
param([switch]$Shared, [string]$Config = "")
. (Join-Path $PSScriptRoot "trinity-common.ps1")
$a = @("uninstall")
if ($Shared) { $a += "--shared" }
if ($Config) { $a += @("--config", $Config) }
Invoke-Trinity $a
exit $script:TrinityExit
