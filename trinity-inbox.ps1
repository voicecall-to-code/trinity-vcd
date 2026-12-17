# Trinity VCD - every-turn check: other rooms' new lines this room has not seen (Windows name). Same as: python trinity.py inbox
# usage: powershell -NoProfile -File trinity-inbox.ps1 [-Config trinity.json] [-Session <room id>]
param([string]$Config = "", [string]$Session = "")
. (Join-Path $PSScriptRoot "trinity-common.ps1")
$a = @("inbox")
if ($Session) { $a += @("--session", $Session) }
if ($Config) { $a += @("--config", $Config) }
Invoke-Trinity $a
exit 0
