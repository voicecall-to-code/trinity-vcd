# Trinity VCD - wait for new lines from other rooms (Windows name kept). Same as: python trinity.py watch
# usage: powershell -NoProfile -File trinity-watch.ps1 [-Config trinity.json] [-Interval 120]
param([string]$Config = "", [int]$Interval = 120)
. (Join-Path $PSScriptRoot "trinity-common.ps1")
$a = @("watch", "--interval", "$Interval")
if ($Config) { $a += @("--config", $Config) }
Invoke-Trinity $a
exit $script:TrinityExit
