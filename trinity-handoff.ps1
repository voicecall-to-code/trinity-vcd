# Trinity VCD - leave a baton for the next room (Windows name kept). Same as: python trinity.py handoff
# usage: powershell -NoProfile -File trinity-handoff.ps1 -Room code -Done "made X" [-Next "check Y"] [-Config trinity.json]
param(
    [Parameter(Mandatory = $true)][string]$Room,
    [Parameter(Mandatory = $true)][string]$Done,
    [string]$Next = "",
    [string]$Config = ""
)
. (Join-Path $PSScriptRoot "trinity-common.ps1")
$a = @("handoff", "--room", $Room, "--done", $Done)
if ($Next) { $a += @("--next", $Next) }
if ($Config) { $a += @("--config", $Config) }
Invoke-Trinity $a
exit $script:TrinityExit
