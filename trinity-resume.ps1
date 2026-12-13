# Trinity VCD - where work happened last (Windows name kept). Same as: python trinity.py resume
# usage: powershell -NoProfile -File trinity-resume.ps1 [-Config trinity.json] [-Lines 15] [-NoFetch] [-TimeoutSec 8]
param([string]$Config = "", [int]$Lines = 15, [switch]$NoFetch, [int]$TimeoutSec = 8)
. (Join-Path $PSScriptRoot "trinity-common.ps1")
$a = @("resume", "--lines", "$Lines", "--timeout", "$TimeoutSec")
if ($NoFetch) { $a += "--no-fetch" }
if ($Config) { $a += @("--config", $Config) }
Invoke-Trinity $a
exit $script:TrinityExit
