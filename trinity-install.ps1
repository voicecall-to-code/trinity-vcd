# Trinity VCD - installer (Windows name kept). Same as: python trinity.py install
# usage: powershell -NoProfile -File trinity-install.ps1 -Repo "C:\path\to\repo" [-Sources "voice=a.md,cloud=b.md"] [-Share] [-Force]
param(
    [Parameter(Mandatory = $true)][string]$Repo,
    [string]$Sources = "",
    [string]$Branch = "",
    [string]$Handoff = "trinity/handoff.md",
    [string]$Replies = "trinity/replies.md",
    [string]$Lang = "",
    [string]$Config = "",
    [switch]$Share,
    [switch]$Force
)
. (Join-Path $PSScriptRoot "trinity-common.ps1")
$a = @("install", "--repo", $Repo, "--handoff", $Handoff, "--replies", $Replies)
if ($Sources) { $a += @("--sources", $Sources) }
if ($Branch) { $a += @("--branch", $Branch) }
if ($Lang) { $a += @("--lang", $Lang) }
if ($Config) { $a += @("--config", $Config) }
if ($Share) { $a += "--share" }
if ($Force) { $a += "--force" }
Invoke-Trinity $a
exit $script:TrinityExit
